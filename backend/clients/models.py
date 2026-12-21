from django.conf import settings
from django.db import models
from django.utils import timezone


class ClientProfile(models.Model):
    ORGANIZATION_TYPES = [
        ('nonprofit', 'Nonprofit'),
        ('community', 'Community Organization'),
        ('student', 'Student Organization'),
        ('education', 'Education Program'),
        ('youth', 'Youth Program'),
        ('other', 'Other'),
    ]

    organization_name = models.CharField(max_length=200)
    organization_type = models.CharField(
        max_length=50,
        choices=ORGANIZATION_TYPES
    )
    mission = models.TextField()
    target_population = models.TextField()
    contact_name = models.CharField(max_length=100)
    contact_email = models.EmailField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.organization_name


class GrantDraft(models.Model):
    STATUS_RESEARCHING = 'researching'
    STATUS_DRAFTING = 'drafting'
    STATUS_SUBMITTED = 'submitted'
    STATUS_UNDER_REVIEW = 'under_review'
    STATUS_ESCALATED = 'escalated'
    STATUS_RESOLVED = 'resolved'
    STATUS_AWARDED = 'awarded'
    STATUS_DECLINED = 'declined'

    STATUS_CHOICES = [
        (STATUS_RESEARCHING, 'Researching'),
        (STATUS_DRAFTING, 'Drafting'),
        (STATUS_SUBMITTED, 'Submitted'),
        (STATUS_UNDER_REVIEW, 'Under Review'),
        (STATUS_ESCALATED, 'Escalated'),
        (STATUS_RESOLVED, 'Resolved'),
        (STATUS_AWARDED, 'Awarded'),
        (STATUS_DECLINED, 'Declined'),
    ]

    # Statuses where the team still has work to do before the deadline.
    ACTIVE_STATUSES = [STATUS_RESEARCHING, STATUS_DRAFTING]
    # Statuses where a decision has been made, so the deadline no longer matters.
    CLOSED_STATUSES = [STATUS_AWARDED, STATUS_DECLINED, STATUS_RESOLVED]
    # Statuses an administrator controls. These grants are read-only in the API.
    LOCKED_STATUSES = [STATUS_ESCALATED, STATUS_RESOLVED]

    client = models.ForeignKey(
        ClientProfile,
        on_delete=models.CASCADE,
        related_name="grant_drafts"
    )

    grant_title = models.CharField(max_length=200)
    problem_statement = models.TextField()
    goals = models.TextField()
    target_population = models.TextField()
    planned_activities = models.TextField()
    budget_summary = models.TextField()
    evaluation_plan = models.TextField()
    photo_filenames = models.JSONField(default=list, blank=True)

    deadline = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_DRAFTING,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.grant_title

    @property
    def days_until_deadline(self):
        if self.deadline is None:
            return None
        return (self.deadline - timezone.localdate()).days


class ReportingRequirement(models.Model):
    grant = models.ForeignKey(
        GrantDraft,
        on_delete=models.CASCADE,
        related_name="reporting_requirements",
    )

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, default="")
    due_date = models.DateField()
    is_complete = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["is_complete", "due_date", "id"]

    def __str__(self):
        return f"{self.title} ({self.grant.grant_title})"

    @property
    def days_until_due(self):
        return (self.due_date - timezone.localdate()).days

    def save(self, *args, **kwargs):
        # Keep completed_at in step with is_complete so it can't drift.
        if self.is_complete and self.completed_at is None:
            self.completed_at = timezone.now()
        elif not self.is_complete:
            self.completed_at = None
        super().save(*args, **kwargs)


class AdminNotification(models.Model):
    """Persistent, Django-admin-visible inbox item for an escalated grant."""

    grant = models.ForeignKey(
        GrantDraft, on_delete=models.CASCADE, related_name="admin_notifications"
    )
    message = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="resolved_grant_notifications",
    )

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Escalation notice for grant #{self.grant_id}"


class GrantRevision(models.Model):
    """Stores a saved snapshot of a grant application."""

    grant = models.ForeignKey(
        GrantDraft,
        on_delete=models.CASCADE,
        related_name="revisions",
    )
    snapshot = models.JSONField()
    stack = models.CharField(
        max_length=4,
        choices=[("undo", "Undo"), ("redo", "Redo")],
        default="undo",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Revision for grant #{self.grant_id}"
