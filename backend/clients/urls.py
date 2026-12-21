from django.urls import path

from .views import (
    GrantTemplateInfoView,
    ClientProfileDetailView,
    ClientProfileListCreateView,
    DeadlineRemindersView,
    GrantDraftDetailView,
    GrantEscalateView,
    GrantResolveView,
    AdminNotificationsView,
    GrantDraftListCreateView,
    GrantJSONExportView,
    GrantUndoView,
    GrantRedoView,
    ReportingRequirementCompleteView,
    ReportingRequirementDetailView,
    ReportingRequirementListCreateView,
    UpcomingDeadlinesView,
)

urlpatterns = [
    path('grant-template/', GrantTemplateInfoView.as_view()),
    path('clients/', ClientProfileListCreateView.as_view()),
    path('clients/<int:pk>/', ClientProfileDetailView.as_view()),

    path('grants/', GrantDraftListCreateView.as_view()),
    path('grants/export/', GrantJSONExportView.as_view()),
    path('grants/upcoming/', UpcomingDeadlinesView.as_view()),
    path('grants/<int:pk>/', GrantDraftDetailView.as_view()),
    path('grants/<int:pk>/undo/', GrantUndoView.as_view()),
    path('grants/<int:pk>/redo/', GrantRedoView.as_view()),
    path('grants/<int:pk>/escalate/', GrantEscalateView.as_view()),
    path('grants/<int:pk>/resolve/', GrantResolveView.as_view()),
    path('admin/notifications/', AdminNotificationsView.as_view()),

    path('reminders/', DeadlineRemindersView.as_view()),

    path('reporting/', ReportingRequirementListCreateView.as_view()),
    path('reporting/<int:pk>/', ReportingRequirementDetailView.as_view()),
    path('reporting/<int:pk>/complete/', ReportingRequirementCompleteView.as_view()),
]
