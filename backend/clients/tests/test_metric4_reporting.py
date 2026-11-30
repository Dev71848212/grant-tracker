"""
Metric 4 / Test 4: Reporting Requirement Completion Accuracy (TC-39, TC-44).
Also covers IR7 (TC-24), ER2 (TC-27), ER3 (TC-28) and ER4 (TC-29).
"""

from rest_framework import status
from rest_framework.test import APITestCase

from clients.models import GrantDraft, ReportingRequirement

from .helpers import in_days, make_client, make_grant, report_metric


class ReportingRequirementTests(APITestCase):
    def setUp(self):
        self.profile = make_client()
        self.grant = make_grant(self.profile, status=GrantDraft.STATUS_AWARDED)

    def create_requirement(self, title="Quarterly progress report", due_in=30, grant=None):
        return self.client.post(
            "/api/reporting/",
            {
                "grant": (grant or self.grant).id,
                "title": title,
                "description": "Narrative and budget update.",
                "due_date": in_days(due_in).isoformat(),
            },
            format="json",
        )

    def test_metric_reporting_completion_accuracy(self):
        titles = ["Q1 report", "Q2 report", "Final narrative", "Budget reconciliation"]

        correct_completion_updates = 0
        total_completion_updates = 0

        for index, title in enumerate(titles):
            total_completion_updates += 1
            created = self.create_requirement(title=title, due_in=10 * (index + 1))
            if created.status_code != status.HTTP_201_CREATED:
                continue

            requirement_id = created.data["id"]
            completed = self.client.post(f"/api/reporting/{requirement_id}/complete/", {}, format="json")
            reloaded = self.client.get(f"/api/reporting/{requirement_id}/")

            if (
                completed.status_code == status.HTTP_200_OK
                and reloaded.data["is_complete"] is True
                and reloaded.data["completed_at"] is not None
            ):
                correct_completion_updates += 1

        report_metric(
            self, "reporting_completion_accuracy", correct_completion_updates, total_completion_updates
        )

    def test_requirement_saves_title_and_due_date(self):
        response = self.create_requirement(due_in=14)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        requirement = ReportingRequirement.objects.get(pk=response.data["id"])
        self.assertEqual(requirement.due_date, in_days(14))
        self.assertFalse(requirement.is_complete)
        self.assertEqual(response.data["grant_title"], self.grant.grant_title)
        self.assertEqual(response.data["client_name"], self.profile.organization_name)

    def test_requirements_only_allowed_on_awarded_grants(self):
        drafting_grant = make_grant(self.profile, status=GrantDraft.STATUS_DRAFTING)
        response = self.create_requirement(grant=drafting_grant)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("grant", response.data)

    def test_due_date_and_title_are_required(self):
        response = self.client.post(
            "/api/reporting/", {"grant": self.grant.id, "title": "   "}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("title", response.data)
        self.assertIn("due_date", response.data)

    def test_due_date_can_be_changed(self):
        requirement_id = self.create_requirement(due_in=5).data["id"]
        response = self.client.patch(
            f"/api/reporting/{requirement_id}/", {"due_date": in_days(45).isoformat()}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["days_until_due"], 45)

    def test_requirement_can_be_reopened(self):
        requirement_id = self.create_requirement().data["id"]
        self.client.post(f"/api/reporting/{requirement_id}/complete/", {}, format="json")
        response = self.client.post(
            f"/api/reporting/{requirement_id}/complete/", {"is_complete": False}, format="json"
        )
        self.assertFalse(response.data["is_complete"])
        self.assertIsNone(response.data["completed_at"])

    def test_completing_through_patch_also_sets_completed_at(self):
        requirement_id = self.create_requirement().data["id"]
        response = self.client.patch(
            f"/api/reporting/{requirement_id}/", {"is_complete": True}, format="json"
        )
        self.assertTrue(response.data["is_complete"])
        self.assertIsNotNone(response.data["completed_at"])

    def test_existing_requirement_still_editable_if_grant_status_changes(self):
        requirement_id = self.create_requirement().data["id"]
        self.grant.status = GrantDraft.STATUS_DECLINED
        self.grant.save()
        response = self.client.put(
            f"/api/reporting/{requirement_id}/",
            {
                "grant": self.grant.id,
                "title": "Renamed report",
                "due_date": in_days(9).isoformat(),
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_incomplete_view_lists_only_outstanding_requirements(self):
        done_id = self.create_requirement(title="Done", due_in=1).data["id"]
        later_id = self.create_requirement(title="Later", due_in=20).data["id"]
        soon_id = self.create_requirement(title="Soon", due_in=2).data["id"]
        overdue_id = self.create_requirement(title="Overdue", due_in=-3).data["id"]
        self.client.post(f"/api/reporting/{done_id}/complete/", {}, format="json")

        response = self.client.get("/api/reporting/?incomplete=true")
        self.assertEqual([item["id"] for item in response.data], [overdue_id, soon_id, later_id])
        self.assertTrue(response.data[0]["is_overdue"])
        self.assertFalse(response.data[1]["is_overdue"])

        everything = self.client.get("/api/reporting/")
        self.assertEqual(len(everything.data), 4)

    def test_filters_by_grant_and_client(self):
        other_profile = make_client(organization_name="Other Org")
        other_grant = make_grant(other_profile, status=GrantDraft.STATUS_AWARDED)
        self.create_requirement()
        self.create_requirement(grant=other_grant)

        by_grant = self.client.get(f"/api/reporting/?grant={other_grant.id}")
        self.assertEqual(len(by_grant.data), 1)
        by_client = self.client.get(f"/api/reporting/?client={self.profile.id}")
        self.assertEqual(len(by_client.data), 1)

    def test_grant_reports_open_requirement_count(self):
        self.create_requirement()
        self.create_requirement()
        response = self.client.get(f"/api/grants/{self.grant.id}/")
        self.assertEqual(response.data["open_reporting_count"], 2)

    def test_completing_unknown_requirement_returns_404(self):
        response = self.client.post("/api/reporting/9999/complete/", {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
