from datetime import date, timedelta

from django.db import transaction

from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import AdminNotification, ClientProfile, GrantDraft, ReportingRequirement
from .deadline_strategy import ReminderService
from .grant_template_factory import get_template_creator
from .serializers import (
    ClientProfileSerializer,
    GrantDraftSerializer,
    ReportingRequirementSerializer,
)

REMINDER_WINDOW_DAYS = 7
TRUE_VALUES = {"1", "true", "yes"}


def parse_positive_int(value, name, default=None, maximum=None):
    if value in (None, ""):
        return default
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValidationError({name: "Must be a whole number."})
    if number < 0:
        raise ValidationError({name: "Must be zero or greater."})
    if maximum is not None and number > maximum:
        raise ValidationError({name: f"Must be {maximum} or less."})
    return number


def grant_queryset():
    return (
        GrantDraft.objects.select_related("client")
        .annotate(
            open_reporting=Count(
                "reporting_requirements",
                filter=Q(reporting_requirements__is_complete=False),
            )
        )
    )


def reject_if_locked(grant, user):
    """Block API changes to escalated and resolved grants.

    Staff are blocked too, so a locked status never enters the Undo/Redo
    history. Staff resolve through the resolve endpoint and can reopen a
    grant in Django Admin.
    """
    if grant.status not in GrantDraft.LOCKED_STATUSES:
        return
    if not user.is_staff:
        raise PermissionDenied(
            "Only an administrator may change an escalated or resolved grant."
        )
    if grant.status == GrantDraft.STATUS_ESCALATED:
        raise ValidationError({"status": "Use the dedicated resolve endpoint."})
    raise ValidationError({"status": "Reopen this grant in Django Admin first."})


# ---------------------------------------------------------------------------
# Client profiles (IR1, IR2)
# ---------------------------------------------------------------------------

class ClientProfileListCreateView(generics.ListCreateAPIView):
    queryset = ClientProfile.objects.order_by("organization_name", "id")
    serializer_class = ClientProfileSerializer


class ClientProfileDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = ClientProfile.objects.all()
    serializer_class = ClientProfileSerializer

    def perform_destroy(self, instance):
        # Deleting a client cascades to its grants and their notifications.
        locked = instance.grant_drafts.filter(
            status__in=GrantDraft.LOCKED_STATUSES
        ).first()
        if locked is not None:
            reject_if_locked(locked, self.request.user)
        instance.delete()


# ---------------------------------------------------------------------------
# Grant drafts, deadlines and status (IR3-IR6, ER1)
# ---------------------------------------------------------------------------

class GrantDraftListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/grants/?client=<id>&status=<status>
    POST /api/grants/
    Filtering happens in the database instead of in the browser (NFR1).
    """

    serializer_class = GrantDraftSerializer

    def get_queryset(self):
        queryset = grant_queryset().order_by("-updated_at", "-id")

        client_id = parse_positive_int(
            self.request.query_params.get("client"), "client"
        )
        if client_id is not None:
            queryset = queryset.filter(client_id=client_id)

        status_value = self.request.query_params.get("status")
        if status_value:
            valid = {choice for choice, _ in GrantDraft.STATUS_CHOICES}
            if status_value not in valid:
                raise ValidationError(
                    {"status": f"Must be one of: {', '.join(sorted(valid))}."}
                )
            queryset = queryset.filter(status=status_value)

        return queryset


class GrantDraftDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = GrantDraftSerializer

    def get_queryset(self):
        return grant_queryset()

    def update(self, request, *args, **kwargs):
        reject_if_locked(self.get_object(), request.user)
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        reject_if_locked(self.get_object(), request.user)
        return super().destroy(request, *args, **kwargs)


# TC-53 / CR-1: Escalation with a persistent administrator inbox.
# The public student app has no coordinator login yet, so starting an
# escalation follows the existing open API. Resolving it is staff-only.
class GrantEscalateView(APIView):
    """POST /api/grants/<id>/escalate/ (only from Under Review)."""

    def post(self, request, pk):
        reason = request.data.get("reason", "")
        if not isinstance(reason, str):
            raise ValidationError({"reason": "Must be a string."})
        reason = reason.strip()[:2000]
        with transaction.atomic():
            grant = get_object_or_404(GrantDraft.objects.select_for_update(), pk=pk)
            if grant.status != GrantDraft.STATUS_UNDER_REVIEW:
                raise ValidationError(
                    {"status": "Only grants Under Review can be escalated."}
                )
            grant.status = GrantDraft.STATUS_ESCALATED
            grant.save(update_fields=["status", "updated_at"])
            notice = AdminNotification.objects.create(
                grant=grant,
                message=reason or f"Urgent review requested for {grant.grant_title}.",
            )
        return Response({"grant": grant.id, "status": grant.status,
                         "notification_id": notice.id}, status=status.HTTP_200_OK)


class GrantResolveView(APIView):
    """POST /api/grants/<id>/resolve/ -- authenticated staff only."""

    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        with transaction.atomic():
            grant = get_object_or_404(GrantDraft.objects.select_for_update(), pk=pk)
            if grant.status != GrantDraft.STATUS_ESCALATED:
                raise ValidationError({"status": "Grant is not escalated."})
            notice = (
                AdminNotification.objects.select_for_update()
                .filter(grant=grant, resolved_at__isnull=True)
                .order_by("-created_at", "-id")
                .first()
            )
            if notice is None:
                raise ValidationError({"status": "No pending notification found."})
            grant.status = GrantDraft.STATUS_RESOLVED
            grant.save(update_fields=["status", "updated_at"])
            notice.resolved_at = timezone.now()
            notice.resolved_by = request.user
            notice.save(update_fields=["resolved_at", "resolved_by"])
        return Response({"grant": grant.id, "status": grant.status,
                         "notification_id": notice.id}, status=status.HTTP_200_OK)


class AdminNotificationsView(APIView):
    """GET /api/admin/notifications/ -- staff-only notification inbox."""

    permission_classes = [IsAdminUser]

    def get(self, request):
        notices = AdminNotification.objects.select_related("grant").filter(
            resolved_at__isnull=True
        )
        records = [
            {"id": n.id, "grant": n.grant_id,
             "grant_title": n.grant.grant_title, "message": n.message,
             "created_at": n.created_at.isoformat()}
            for n in notices
        ]
        return Response({"count": len(records), "notifications": records})


class GrantJSONExportView(APIView):
    """GET /api/grants/export/?client=<id> -- download-safe JSON for one client.

    This is client FILTERING, not authentication/authorization. The current
    student application's API has no user ownership enforcement.
    """

    def get(self, request):
        client_id = parse_positive_int(request.query_params.get("client"), "client")
        if not client_id:
            raise ValidationError({"client": "A positive client ID is required."})
        get_object_or_404(ClientProfile, pk=client_id)

        grants = GrantDraft.objects.filter(client_id=client_id).order_by("id")
        records = [
            {
                "id": grant.id,
                "client": grant.client_id,
                "grant_title": grant.grant_title,
                "deadline": grant.deadline.isoformat() if grant.deadline else None,
                "status": grant.status,
                "problem_statement": grant.problem_statement,
                "goals": grant.goals,
                "target_population": grant.target_population,
                "planned_activities": grant.planned_activities,
                "budget_summary": grant.budget_summary,
                "evaluation_plan": grant.evaluation_plan,
                "photo_filenames": list(grant.photo_filenames or []),
                "created_at": grant.created_at.isoformat(),
                "updated_at": grant.updated_at.isoformat(),
            }
            for grant in grants
        ]
        return JsonResponse(
            {"schema_version": 1, "client": client_id, "count": len(records), "grants": records},
            json_dumps_params={"indent": 2},
        )


class UpcomingDeadlinesView(generics.ListAPIView):
    """
    GET /api/grants/upcoming/?client=<id>&days=<n>&include_overdue=true

    Grants with a deadline that are still open (not Awarded or Declined),
    soonest first. Without `days`, every future deadline is returned (ER1).
    """

    serializer_class = GrantDraftSerializer
    pagination_class = None

    def get_queryset(self):
        params = self.request.query_params
        today = timezone.localdate()

        queryset = (
            grant_queryset()
            .filter(deadline__isnull=False)
            .exclude(status__in=GrantDraft.CLOSED_STATUSES)
        )

        if params.get("include_overdue", "").lower() not in TRUE_VALUES:
            queryset = queryset.filter(deadline__gte=today)

        days = parse_positive_int(params.get("days"), "days", maximum=3650)
        if days is not None:
            queryset = queryset.filter(deadline__lte=today + timedelta(days=days))

        client_id = parse_positive_int(params.get("client"), "client")
        if client_id is not None:
            queryset = queryset.filter(client_id=client_id)

        return queryset.order_by("deadline", "grant_title", "id")


class DeadlineRemindersView(APIView):
    """
    GET /api/reminders/?client=<id>

    In-app reminders for grants whose deadline is within the next 7 days
    and that have not been submitted yet (TC-52). Overdue unsubmitted grants
    are included as well so they are not silently dropped.
    """

    def get(self, request):
        today = timezone.localdate()
        window_end = today + timedelta(days=REMINDER_WINDOW_DAYS)

        queryset = grant_queryset().filter(
            deadline__isnull=False,
            deadline__lte=window_end,
            status__in=GrantDraft.ACTIVE_STATUSES,
        )

        client_id = parse_positive_int(request.query_params.get("client"), "client")
        if client_id is not None:
            queryset = queryset.filter(client_id=client_id)

        reminders = []
        for grant in queryset.order_by("deadline", "id"):
            days = grant.days_until_deadline
            level, message = ReminderService().describe(
                grant.grant_title, grant.deadline, days
            )

            reminders.append(
                {
                    "grant": grant.id,
                    "grant_title": grant.grant_title,
                    "client": grant.client_id,
                    "client_name": grant.client.organization_name,
                    "deadline": grant.deadline.isoformat(),
                    "days_until_deadline": days,
                    "status": grant.status,
                    "status_display": grant.get_status_display(),
                    "level": level,
                    "message": message,
                }
            )

        return Response(
            {
                "window_days": REMINDER_WINDOW_DAYS,
                "count": len(reminders),
                "reminders": reminders,
            }
        )


# ---------------------------------------------------------------------------
# Reporting requirements (IR7, ER2-ER4)
# ---------------------------------------------------------------------------

class ReportingRequirementListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/reporting/?grant=<id>&client=<id>&incomplete=true
    POST /api/reporting/
    """

    serializer_class = ReportingRequirementSerializer

    def get_queryset(self):
        params = self.request.query_params
        queryset = ReportingRequirement.objects.select_related("grant__client")

        grant_id = parse_positive_int(params.get("grant"), "grant")
        if grant_id is not None:
            queryset = queryset.filter(grant_id=grant_id)

        client_id = parse_positive_int(params.get("client"), "client")
        if client_id is not None:
            queryset = queryset.filter(grant__client_id=client_id)

        if params.get("incomplete", "").lower() in TRUE_VALUES:
            queryset = queryset.filter(is_complete=False)

        return queryset.order_by("is_complete", "due_date", "id")


class ReportingRequirementDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = ReportingRequirement.objects.select_related("grant__client")
    serializer_class = ReportingRequirementSerializer


class ReportingRequirementCompleteView(APIView):
    """
    POST /api/reporting/<id>/complete/            -> mark complete (ER3)
    POST /api/reporting/<id>/complete/ {"is_complete": false} -> reopen
    """

    def post(self, request, pk):
        requirement = get_object_or_404(
            ReportingRequirement.objects.select_related("grant__client"), pk=pk
        )

        value = request.data.get("is_complete", True)
        if isinstance(value, str):
            value = value.lower() in TRUE_VALUES
        requirement.is_complete = bool(value)
        requirement.save()

        serializer = ReportingRequirementSerializer(requirement)
        return Response(serializer.data, status=status.HTTP_200_OK)


class GrantUndoView(APIView):
    """Restore the latest saved grant revision."""

    def post(self, request, pk):
        from django.db import transaction
        from .models import GrantRevision
        from .grant_memento import GrantDraftEditor, GrantSnapshot

        with transaction.atomic():
            grant = get_object_or_404(
                GrantDraft.objects.select_for_update(), pk=pk
            )
            reject_if_locked(grant, request.user)

            previous = (
                GrantRevision.objects.filter(grant=grant, stack="undo")
                .order_by("-created_at", "-id")
                .first()
            )

            if previous is None:
                return Response(
                    {"detail": "Nothing to undo."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            editor = GrantDraftEditor(
                **{
                    field: (
                        getattr(grant, field).isoformat()
                        if field == "deadline" and getattr(grant, field)
                        else getattr(grant, field) or ""
                        if field == "deadline"
                        else getattr(grant, field)
                    )
                    for field in GrantDraftEditor.FIELDS
                }
            )

            current_snapshot = editor.save()

            GrantRevision.objects.create(
                grant=grant,
                stack="redo",
                snapshot={
                    field: getattr(current_snapshot, field)
                    for field in editor.FIELDS
                },
            )

            editor.restore(GrantSnapshot(**previous.snapshot))

            for field in editor.FIELDS:
                value = getattr(editor, field)
                if field == "deadline":
                    value = date.fromisoformat(value) if value else None
                elif field == "photo_filenames":
                    value = list(value)
                setattr(grant, field, value)

            grant.save()
            previous.delete()

        return Response(GrantDraftSerializer(grant).data)


class GrantRedoView(APIView):
    """Reapply the latest undone grant revision."""

    def post(self, request, pk):
        from django.db import transaction
        from .models import GrantRevision
        from .grant_memento import GrantDraftEditor, GrantSnapshot

        with transaction.atomic():
            grant = get_object_or_404(
                GrantDraft.objects.select_for_update(), pk=pk
            )
            reject_if_locked(grant, request.user)

            next_revision = (
                GrantRevision.objects.filter(grant=grant, stack="redo")
                .order_by("-created_at", "-id")
                .first()
            )

            if next_revision is None:
                return Response(
                    {"detail": "Nothing to redo."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            current = {
                field: (
                    grant.deadline.isoformat()
                    if grant.deadline else ""
                ) if field == "deadline" else getattr(grant, field)
                for field in GrantDraftEditor.FIELDS
            }

            editor = GrantDraftEditor(**current)
            current_snapshot = editor.save()

            GrantRevision.objects.create(
                grant=grant,
                stack="undo",
                snapshot={
                    field: getattr(current_snapshot, field)
                    for field in editor.FIELDS
                },
            )

            editor.restore(GrantSnapshot(**next_revision.snapshot))

            for field in editor.FIELDS:
                value = getattr(editor, field)
                if field == "deadline":
                    value = date.fromisoformat(value) if value else None
                elif field == "photo_filenames":
                    value = list(value)
                setattr(grant, field, value)

            grant.save()
            next_revision.delete()

        return Response(GrantDraftSerializer(grant).data)


class GrantTemplateInfoView(APIView):
    """Return Factory Method guidance for a selected organization type."""

    def get(self, request):
        kind = request.query_params.get("organization_type", "nonprofit")
        try:
            template = get_template_creator(kind).create_template()
        except ValueError:
            return Response(
                {"organization_type": ["Unsupported organization type."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(template.as_dict())
