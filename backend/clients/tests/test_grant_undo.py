"""Test restoring a grant using the Undo API."""

from django.test import TestCase
from rest_framework.test import APIClient

from clients.models import ClientProfile, GrantDraft, GrantRevision


class GrantUndoAPITests(TestCase):

    def test_undo_restores_previous_budget(self):
        client = ClientProfile.objects.create(
            organization_name="Community Nonprofit",
            organization_type="nonprofit",
            mission="Help local families",
            target_population="Families",
            contact_name="Test User",
            contact_email="test@example.com",
        )

        grant = GrantDraft.objects.create(
            client=client,
            grant_title="Community Grant",
            problem_statement="Families need support",
            goals="Help 50 families",
            target_population="Local families",
            planned_activities="Community workshops",
            budget_summary="$5,000",
            evaluation_plan="Track participation",
        )

        api = APIClient()

        update_response = api.patch(
            f"/api/grants/{grant.id}/",
            {"budget_summary": "$8,000"},
            format="json",
        )

        self.assertEqual(update_response.status_code, 200)
        self.assertEqual(
            GrantRevision.objects.filter(
                grant=grant, stack="undo"
            ).count(),
            1,
        )

        undo_response = api.post(
            f"/api/grants/{grant.id}/undo/",
            format="json",
        )

        self.assertEqual(undo_response.status_code, 200)

        grant.refresh_from_db()
        self.assertEqual(grant.budget_summary, "$5,000")

        self.assertEqual(
            GrantRevision.objects.filter(
                grant=grant, stack="redo"
            ).count(),
            1,
        )

    def test_undo_then_redo_restores_edited_budget(self):
        client = ClientProfile.objects.create(
            organization_name="Test Nonprofit",
            organization_type="nonprofit",
            mission="Help families",
            target_population="Families",
            contact_name="Test User",
            contact_email="test@example.com",
        )

        grant = GrantDraft.objects.create(
            client=client,
            grant_title="Community Grant",
            problem_statement="Families need support",
            goals="Help 50 families",
            target_population="Local families",
            planned_activities="Workshops",
            budget_summary="$5,000",
            evaluation_plan="Track attendance",
        )

        api = APIClient()
        url = f"/api/grants/{grant.id}/"

        # Edit the grant.
        response = api.patch(
            url,
            {"budget_summary": "$8,000"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)

        # Undo the edit.
        response = api.post(url + "undo/", format="json")
        self.assertEqual(response.status_code, 200)

        grant.refresh_from_db()
        self.assertEqual(grant.budget_summary, "$5,000")

        # Redo the edit.
        response = api.post(url + "redo/", format="json")
        self.assertEqual(response.status_code, 200)

        grant.refresh_from_db()
        self.assertEqual(grant.budget_summary, "$8,000")

        # The redo stack should now be empty.
        self.assertFalse(
            GrantRevision.objects.filter(
                grant=grant,
                stack="redo",
            ).exists()
        )


class GrantDeadlineUndoRedoTests(TestCase):
    def test_undo_redo_with_deadline(self):
        from datetime import date

        client = ClientProfile.objects.create(
            organization_name="Deadline Test Organization",
            organization_type="nonprofit",
            mission="Help students",
            target_population="Students",
            contact_name="Test User",
            contact_email="test@example.com",
        )

        grant = GrantDraft.objects.create(
            client=client,
            grant_title="Original Grant",
            deadline=date(2027, 1, 8),
            problem_statement="Need funding",
            goals="Support students",
            target_population="Students",
            planned_activities="Workshops",
            budget_summary="$5,000",
            evaluation_plan="Track attendance",
        )

        api = APIClient()
        url = f"/api/grants/{grant.id}/"

        response = api.patch(
            url, {"grant_title": "Updated Grant"}, format="json"
        )
        self.assertEqual(response.status_code, 200)

        response = api.post(url + "undo/", format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["grant_title"], "Original Grant")
        self.assertEqual(response.data["deadline"], "2027-01-08")

        response = api.post(url + "redo/", format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["grant_title"], "Updated Grant")
        self.assertEqual(response.data["deadline"], "2027-01-08")
