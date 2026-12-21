"""
IR8 (TC-25) and NFR2 (TC-31): every kind of grant data is stored in the
database and comes back unchanged.
"""

from rest_framework.test import APITestCase

from clients.models import ClientProfile, GrantDraft, ReportingRequirement

from .helpers import grant_payload, in_days, profile_payload


class PersistenceTests(APITestCase):
    def test_full_workflow_round_trip(self):
        profile = self.client.post("/api/clients/", profile_payload(), format="json").data

        draft_input = grant_payload(
            profile["id"], deadline=in_days(21).isoformat(), status="researching"
        )
        grant = self.client.post("/api/grants/", draft_input, format="json").data
        self.client.patch(f"/api/grants/{grant['id']}/", {"status": "awarded"}, format="json")

        requirement = self.client.post(
            "/api/reporting/",
            {"grant": grant["id"], "title": "Final report", "due_date": in_days(60).isoformat()},
            format="json",
        ).data
        self.client.post(f"/api/reporting/{requirement['id']}/complete/", {}, format="json")

        # Read straight from the database, not from any API response.
        stored_profile = ClientProfile.objects.get(pk=profile["id"])
        stored_grant = GrantDraft.objects.get(pk=grant["id"])
        stored_requirement = ReportingRequirement.objects.get(pk=requirement["id"])

        for field, value in profile_payload().items():
            self.assertEqual(getattr(stored_profile, field), value)
        for field in ["grant_title", "problem_statement", "goals", "budget_summary", "evaluation_plan"]:
            self.assertEqual(getattr(stored_grant, field), draft_input[field])
        self.assertEqual(stored_grant.deadline, in_days(21))
        self.assertEqual(stored_grant.status, "awarded")
        self.assertEqual(stored_grant.client_id, profile["id"])
        self.assertEqual(stored_requirement.due_date, in_days(60))
        self.assertTrue(stored_requirement.is_complete)

    def test_failed_update_does_not_change_saved_data(self):
        profile = self.client.post("/api/clients/", profile_payload(), format="json").data
        grant = self.client.post("/api/grants/", grant_payload(profile["id"]), format="json").data

        bad = grant_payload(profile["id"], grant_title="", goals="Changed goals")
        response = self.client.put(f"/api/grants/{grant['id']}/", bad, format="json")

        self.assertEqual(response.status_code, 400)
        self.assertEqual(GrantDraft.objects.get(pk=grant["id"]).goals, grant["goals"])

    def test_deleting_a_profile_removes_its_grants_and_requirements(self):
        profile = self.client.post("/api/clients/", profile_payload(), format="json").data
        grant = self.client.post(
            "/api/grants/", grant_payload(profile["id"], status="awarded"), format="json"
        ).data
        self.client.post(
            "/api/reporting/",
            {"grant": grant["id"], "title": "Report", "due_date": in_days(5).isoformat()},
            format="json",
        )
        self.client.delete(f"/api/clients/{profile['id']}/")

        self.assertFalse(GrantDraft.objects.exists())
        self.assertFalse(ReportingRequirement.objects.exists())
