"""TC-53: persistent escalation, administrator notification, and authorization."""

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from clients.models import AdminNotification, GrantDraft
from .helpers import make_client, make_grant, grant_payload


class GrantEscalationAPITests(APITestCase):
    def setUp(self):
        profile = make_client()
        self.grant = make_grant(profile, status=GrantDraft.STATUS_UNDER_REVIEW)
        self.escalate_url = f"/api/grants/{self.grant.id}/escalate/"
        self.resolve_url = f"/api/grants/{self.grant.id}/resolve/"
        self.detail_url = f"/api/grants/{self.grant.id}/"
        User = get_user_model()
        self.member = User.objects.create_user(username="member_tc53", password="test-password")
        self.staff = User.objects.create_user(
            username="admin_tc53", password="test-password", is_staff=True
        )

    def escalate(self):
        response = self.client.post(
            self.escalate_url, {"reason": "Urgent review needed"}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        return response

    def test_under_review_escalates_and_notification_is_saved(self):
        response = self.escalate()
        self.grant.refresh_from_db()
        self.assertEqual(self.grant.status, GrantDraft.STATUS_ESCALATED)
        notice = AdminNotification.objects.get(grant=self.grant)
        self.assertEqual(notice.message, "Urgent review needed")
        self.assertEqual(response.data["notification_id"], notice.id)
        self.assertIsNone(notice.resolved_at)

    def test_invalid_start_status_cannot_escalate(self):
        self.grant.status = GrantDraft.STATUS_DRAFTING
        self.grant.save()
        result = self.client.post(self.escalate_url, format="json")
        self.assertEqual(result.status_code, 400)
        self.assertFalse(AdminNotification.objects.exists())

    def test_duplicate_escalation_does_not_duplicate_notification(self):
        self.escalate()
        self.assertEqual(self.client.post(self.escalate_url, format="json").status_code, 400)
        self.assertEqual(AdminNotification.objects.count(), 1)

    def test_member_cannot_resolve_or_bypass_via_edit_delete_undo(self):
        self.escalate()
        self.client.force_authenticate(user=self.member)
        self.assertEqual(self.client.post(self.resolve_url, format="json").status_code, 403)
        self.assertEqual(
            self.client.patch(self.detail_url, {"status": "awarded"}, format="json").status_code,
            403,
        )
        self.assertEqual(self.client.delete(self.detail_url).status_code, 403)
        self.assertEqual(self.client.post(self.detail_url + "undo/").status_code, 403)
        self.grant.refresh_from_db()
        self.assertEqual(self.grant.status, GrantDraft.STATUS_ESCALATED)

    def test_staff_resolves_and_notification_remains_persisted(self):
        self.escalate()
        self.client.force_authenticate(user=self.staff)
        response = self.client.post(self.resolve_url, format="json")
        self.assertEqual(response.status_code, 200)
        self.grant.refresh_from_db()
        self.assertEqual(self.grant.status, GrantDraft.STATUS_RESOLVED)
        notice = AdminNotification.objects.get(grant=self.grant)
        self.assertIsNotNone(notice.resolved_at)
        self.assertEqual(notice.resolved_by, self.staff)
        self.assertEqual(self.client.post(self.resolve_url, format="json").status_code, 400)

    def test_admin_inbox_is_staff_only(self):
        self.escalate()
        url = "/api/admin/notifications/"
        self.assertEqual(self.client.get(url).status_code, 403)
        self.client.force_authenticate(user=self.member)
        self.assertEqual(self.client.get(url).status_code, 403)
        self.client.force_authenticate(user=self.staff)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["notifications"][0]["grant"], self.grant.id)

    def test_direct_escalated_or_resolved_status_is_rejected(self):
        for status_value in [GrantDraft.STATUS_ESCALATED, GrantDraft.STATUS_RESOLVED]:
            response = self.client.patch(
                self.detail_url, {"status": status_value}, format="json"
            )
            self.assertEqual(response.status_code, 400)
        extra_client = make_client(organization_name="Another Foundation")
        result = self.client.post(
            "/api/grants/",
            grant_payload(extra_client.id, status=GrantDraft.STATUS_ESCALATED),
            format="json",
        )
        self.assertEqual(result.status_code, 400)
