# CR-1: Grant Escalation (TC-53)

## Workflow

1. Grant coordinator selects **Under Review** from a saved grant's status control.
2. On that draft, click **Escalate for Admin Review**.
3. `POST /api/grants/<id>/escalate/` requires Under Review, sets `status=escalated`,
   and creates a persisted `AdminNotification`. Optional body: `{"reason":"..."}`.
4. Django staff can inspect notifications in `/admin/` (Admin Notifications) or via
   `GET /api/admin/notifications/` while authenticated as staff.
5. Django staff can `POST /api/grants/<id>/resolve/` to set `status=resolved`.
   Resolution time and staff account are saved to the notification.

## Authorization

Resolve and notification-inbox routes require a real Django authenticated
`is_staff` user. Anonymous and non-staff users receive HTTP 403.
Normal PATCH/PUT/DELETE and Undo/Redo cannot bypass an escalated grant.
Direct PATCH/POST setting `escalated` or `resolved` is blocked: use the actions.

The existing student frontend has no coordinator login, so initiating an
escalation is not yet authentication-gated. The admin API can be exercised
through Django's browsable API with a Django staff login (and CSRF protection).
An in-app admin resolution screen is not included; use Django Admin plus the
protected endpoint. This is not a complete production authorization solution.

## Testing

`python manage.py test clients.tests.test_phase3_escalation -v 2`

Seven tests cover role enforcement, persistence, invalid transitions, direct
status bypass protection, admin inbox, and duplicate escalation behavior.
