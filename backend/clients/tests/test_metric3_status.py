"""
Metric 3 / Test 3: Application Status Tracking Accuracy (TC-38, TC-43).
Also covers IR6 (TC-23) and the status half of TC-16.
"""

from rest_framework import status
from rest_framework.test import APITestCase

from clients.models import GrantDraft

from .helpers import grant_payload, make_client, make_grant, report_metric

STATUS_SEQUENCE = ["researching", "drafting", "submitted", "awarded", "declined"]


class ApplicationStatusTests(APITestCase):
    def setUp(self):
        self.profile = make_client()

    def test_metric_status_tracking_accuracy(self):
        grant = make_grant(self.profile)

        correct_status_updates = 0
        total_status_updates = 0

        for selected_status in STATUS_SEQUENCE:
            total_status_updates += 1
            response = self.client.patch(
                f"/api/grants/{grant.id}/", {"status": selected_status}, format="json"
            )
            if response.status_code != status.HTTP_200_OK:
                continue

            reloaded = self.client.get(f"/api/grants/{grant.id}/")
            if reloaded.data["status"] == selected_status:
                correct_status_updates += 1

        report_metric(self, "status_tracking_accuracy", correct_status_updates, total_status_updates)

        grant.refresh_from_db()
        self.assertEqual(grant.status, "declined")

    def test_status_choices_match_the_requirements(self):
        labels = [label for _value, label in GrantDraft.STATUS_CHOICES]
        self.assertEqual(labels, ["Researching", "Drafting", "Submitted", "Under Review", "Escalated", "Resolved", "Awarded", "Declined"])

    def test_new_drafts_default_to_drafting(self):
        response = self.client.post("/api/grants/", grant_payload(self.profile.id), format="json")
        self.assertEqual(response.data["status"], "drafting")
        self.assertEqual(response.data["status_display"], "Drafting")

    def test_unknown_status_is_rejected(self):
        grant = make_grant(self.profile)
        response = self.client.patch(f"/api/grants/{grant.id}/", {"status": "pending"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        grant.refresh_from_db()
        self.assertEqual(grant.status, "drafting")

    def test_grants_can_be_filtered_by_status(self):
        make_grant(self.profile, status="submitted")
        make_grant(self.profile, status="drafting")
        response = self.client.get("/api/grants/?status=submitted")
        self.assertEqual([grant["status"] for grant in response.data], ["submitted"])
        self.assertEqual(self.client.get("/api/grants/?status=bogus").status_code, 400)
