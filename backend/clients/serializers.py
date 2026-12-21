from rest_framework import serializers

from .models import ClientProfile, GrantDraft, ReportingRequirement


class ClientProfileSerializer(serializers.ModelSerializer):
    organization_type_display = serializers.CharField(
        source="get_organization_type_display", read_only=True
    )

    class Meta:
        model = ClientProfile
        fields = '__all__'


class GrantDraftSerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(
        source="client.organization_name", read_only=True
    )
    status_display = serializers.CharField(
        source="get_status_display", read_only=True
    )
    days_until_deadline = serializers.IntegerField(read_only=True)
    open_reporting_count = serializers.SerializerMethodField()
    # A bare JSONField accepts any JSON, which breaks Undo and the export.
    photo_filenames = serializers.ListField(
        child=serializers.CharField(), required=False
    )

    class Meta:
        model = GrantDraft
        fields = '__all__'

    def validate_status(self, value):
        # Escalation/resolution must run through the audited API actions.
        if value in {GrantDraft.STATUS_ESCALATED, GrantDraft.STATUS_RESOLVED}:
            raise serializers.ValidationError(
                "Use the dedicated escalate/resolve endpoint for this status."
            )
        return value

    def update(self, instance, validated_data):
        """Save the previous grant version before editing."""

        from django.db import transaction
        from .models import GrantRevision
        from .grant_memento import GrantDraftEditor

        # Don't create a revision if nothing actually changed.
        changed = any(
            getattr(instance, field) != value
            for field, value in validated_data.items()
        )

        if not changed:
            return instance

        # Build a Memento from the current saved grant.
        editor = GrantDraftEditor(
            grant_title=instance.grant_title,
            deadline=instance.deadline.isoformat() if instance.deadline else "",
            status=instance.status,
            problem_statement=instance.problem_statement,
            goals=instance.goals,
            target_population=instance.target_population,
            planned_activities=instance.planned_activities,
            budget_summary=instance.budget_summary,
            evaluation_plan=instance.evaluation_plan,
            photo_filenames=instance.photo_filenames,
        )

        snapshot = editor.save()

        # Save the snapshot and the new grant together.
        with transaction.atomic():
            # A new edit clears the previous redo history.
            GrantRevision.objects.filter(
                grant=instance,
                stack="redo",
            ).delete()

            GrantRevision.objects.create(
                grant=instance,
                stack="undo",
                snapshot={
                    field: getattr(snapshot, field)
                    for field in editor.FIELDS
                },
            )

            return super().update(instance, validated_data)

    def get_open_reporting_count(self, obj):
        # Uses the annotated value from the view when present to avoid
        # one extra query per grant.
        annotated = getattr(obj, "open_reporting", None)
        if annotated is not None:
            return annotated
        return obj.reporting_requirements.filter(is_complete=False).count()


class ReportingRequirementSerializer(serializers.ModelSerializer):
    grant_title = serializers.CharField(
        source="grant.grant_title", read_only=True
    )
    client = serializers.IntegerField(source="grant.client_id", read_only=True)
    client_name = serializers.CharField(
        source="grant.client.organization_name", read_only=True
    )
    days_until_due = serializers.IntegerField(read_only=True)
    is_overdue = serializers.SerializerMethodField()

    class Meta:
        model = ReportingRequirement
        fields = '__all__'
        read_only_fields = ["completed_at", "created_at", "updated_at"]
    
    
    def get_is_overdue(self, obj):
        return not obj.is_complete and obj.days_until_due < 0

    def validate_title(self, value):
        if not value.strip():
            raise serializers.ValidationError("Title cannot be blank.")
        return value.strip()

    def validate_grant(self, grant):
        # Reporting requirements are post-award obligations (IR7).
        # An existing requirement keeps its grant even if that grant's
        # status later changes.
        if self.instance is not None and self.instance.grant_id == grant.id:
            return grant
        if grant.status != GrantDraft.STATUS_AWARDED:
            raise serializers.ValidationError(
                "Reporting requirements can only be added to awarded grants."
            )
        return grant
