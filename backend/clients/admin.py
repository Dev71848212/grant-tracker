from django.contrib import admin

from .models import ClientProfile, GrantDraft, ReportingRequirement


@admin.register(ClientProfile)
class ClientProfileAdmin(admin.ModelAdmin):
    list_display = ("organization_name", "organization_type", "contact_name", "created_at")
    list_filter = ("organization_type",)
    search_fields = ("organization_name", "contact_name", "contact_email")


class ReportingRequirementInline(admin.TabularInline):
    model = ReportingRequirement
    extra = 0
    fields = ("title", "due_date", "is_complete", "completed_at")
    readonly_fields = ("completed_at",)


@admin.register(GrantDraft)
class GrantDraftAdmin(admin.ModelAdmin):
    list_display = ("grant_title", "client", "status", "deadline", "updated_at")
    list_filter = ("status",)
    search_fields = ("grant_title", "client__organization_name")
    inlines = [ReportingRequirementInline]


@admin.register(ReportingRequirement)
class ReportingRequirementAdmin(admin.ModelAdmin):
    list_display = ("title", "grant", "due_date", "is_complete")
    list_filter = ("is_complete",)
    search_fields = ("title", "grant__grant_title")
