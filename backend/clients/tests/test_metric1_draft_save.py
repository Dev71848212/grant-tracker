"""
Metric 1 / Test 1: Grant Draft Save Success Rate (TC-36, TC-41).
Also covers IR3 (TC-19) and IR4 (TC-20): guided template fields, saving,
reopening and editing drafts without creating duplicates.
"""

from rest_framework import status
from rest_framework.test import APITestCase

from clients.models import GrantDraft

from .helpers import grant_payload, make_client, report_metric

TEMPLATE_FIELDS = [
    "grant_title",
    "problem_statement",
    "goals",
    "target_population",
    "planned_activities",
    "budget_summary",
    "evaluation_plan",
]


class GrantDraftSaveTests(APITestCase):
    def setUp(self):
        self.profile = make_client()

    def test_metric_draft_save_success_rate(self):
        drafts = [
            grant_payload(self.profile.id),
            grant_payload(self.profile.id, grant_title="Community Garden Expansion"),
            grant_payload(self.profile.id, grant_title="Youth Mentoring", deadline="2027-03-01"),
            grant_payload(self.profile.id, grant_title="Literacy Nights", status="researching"),
            grant_payload(
                self.profile.id,
                grant_title="Senior Meals – Ñandú Café",
                # DRF trims leading/trailing spaces, so the sample text has none.
                problem_statement=("Long text with unicode ✓ and line\nbreaks. " * 50).strip(),
            ),
        ]

        successful_saves = 0
        total_save_attempts = 0

        for payload in drafts:
            total_save_attempts += 1
            response = self.client.post("/api/grants/", payload, format="json")
            if response.status_code != status.HTTP_201_CREATED:
                continue

            # "Refresh": request the draft again and compare to what was entered.
            reloaded = self.client.get(f"/api/grants/{response.data['id']}/")
            if reloaded.status_code == status.HTTP_200_OK and all(
                reloaded.data[field] == payload[field] for field in TEMPLATE_FIELDS
            ):
                successful_saves += 1

        report_metric(self, "draft_save_success_rate", successful_saves, total_save_attempts)

    def test_draft_is_linked_to_its_client_profile(self):
        response = self.client.post("/api/grants/", grant_payload(self.profile.id), format="json")
        self.assertEqual(response.data["client"], self.profile.id)
        self.assertEqual(response.data["client_name"], self.profile.organization_name)

    def test_editing_a_draft_updates_it_without_duplicates(self):
        created = self.client.post("/api/grants/", grant_payload(self.profile.id), format="json")
        draft_id = created.data["id"]

        updated_payload = grant_payload(self.profile.id, goals="Serve 90 students.")
        response = self.client.put(f"/api/grants/{draft_id}/", updated_payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(GrantDraft.objects.count(), 1)
        self.assertEqual(GrantDraft.objects.get(pk=draft_id).goals, "Serve 90 students.")

    def test_drafts_can_be_filtered_by_client(self):
        other_profile = make_client(organization_name="Other Org")
        self.client.post("/api/grants/", grant_payload(self.profile.id), format="json")
        self.client.post("/api/grants/", grant_payload(other_profile.id), format="json")

        response = self.client.get(f"/api/grants/?client={self.profile.id}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["client"], self.profile.id)

    def test_invalid_client_filter_returns_400(self):
        response = self.client.get("/api/grants/?client=abc")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_draft_missing_required_field_is_rejected(self):
        response = self.client.post(
            "/api/grants/", grant_payload(self.profile.id, grant_title=""), format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("grant_title", response.data)
        self.assertEqual(GrantDraft.objects.count(), 0)
