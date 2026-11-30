"""
Metric 2 / Test 2: Grant Deadline Tracking Accuracy (TC-37, TC-42).
Also covers IR5 (TC-22), ER1 (TC-26) and the deadline half of TC-16.
"""

from rest_framework import status
from rest_framework.test import APITestCase

from clients.models import GrantDraft

from .helpers import grant_payload, in_days, make_client, make_grant, report_metric


class GrantDeadlineTests(APITestCase):
    def setUp(self):
        self.profile = make_client()

    def test_metric_deadline_tracking_accuracy(self):
        known_dates = [
            in_days(0).isoformat(),     # due today still counts as upcoming
            in_days(1).isoformat(),
            in_days(30).isoformat(),
            in_days(180).isoformat(),
            in_days(730).isoformat(),
        ]

        correct_deadlines = 0
        total_deadlines_tested = 0

        for index, deadline in enumerate(known_dates):
            total_deadlines_tested += 1
            created = self.client.post(
                "/api/grants/",
                grant_payload(self.profile.id, grant_title=f"Grant {index}", deadline=deadline),
                format="json",
            )
            if created.status_code != status.HTTP_201_CREATED:
                continue

            reloaded = self.client.get(f"/api/grants/{created.data['id']}/")
            upcoming = self.client.get("/api/grants/upcoming/")
            listed = {grant["id"]: grant["deadline"] for grant in upcoming.data}

            if (
                reloaded.data["deadline"] == deadline
                and listed.get(created.data["id"]) == deadline
            ):
                correct_deadlines += 1

        report_metric(self, "deadline_tracking_accuracy", correct_deadlines, total_deadlines_tested)

    def test_deadline_can_be_added_to_an_existing_grant(self):
        grant = make_grant(self.profile)
        response = self.client.patch(
            f"/api/grants/{grant.id}/", {"deadline": "2027-05-15"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        grant.refresh_from_db()
        self.assertEqual(grant.deadline.isoformat(), "2027-05-15")

    def test_deadline_can_be_cleared(self):
        grant = make_grant(self.profile, deadline=in_days(5))
        response = self.client.patch(f"/api/grants/{grant.id}/", {"deadline": None}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsNone(response.data["deadline"])
        self.assertIsNone(response.data["days_until_deadline"])

    def test_invalid_deadline_is_rejected(self):
        response = self.client.post(
            "/api/grants/", grant_payload(self.profile.id, deadline="2027-02-30"), format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("deadline", response.data)

    def test_upcoming_view_is_sorted_and_only_includes_open_future_grants(self):
        later = make_grant(self.profile, grant_title="Later", deadline=in_days(20))
        sooner = make_grant(self.profile, grant_title="Sooner", deadline=in_days(3))
        make_grant(self.profile, grant_title="Past", deadline=in_days(-2))
        make_grant(self.profile, grant_title="No deadline")
        make_grant(self.profile, grant_title="Won", deadline=in_days(4), status=GrantDraft.STATUS_AWARDED)
        make_grant(self.profile, grant_title="Lost", deadline=in_days(4), status=GrantDraft.STATUS_DECLINED)

        response = self.client.get("/api/grants/upcoming/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([grant["id"] for grant in response.data], [sooner.id, later.id])
        self.assertEqual(response.data[0]["days_until_deadline"], 3)

    def test_upcoming_view_filters(self):
        other_profile = make_client(organization_name="Other Org")
        mine = make_grant(self.profile, deadline=in_days(2))
        make_grant(self.profile, deadline=in_days(40))
        make_grant(other_profile, deadline=in_days(2))
        overdue = make_grant(self.profile, deadline=in_days(-1))

        within_week = self.client.get(f"/api/grants/upcoming/?days=7&client={self.profile.id}")
        self.assertEqual([grant["id"] for grant in within_week.data], [mine.id])

        with_overdue = self.client.get(
            f"/api/grants/upcoming/?include_overdue=true&days=7&client={self.profile.id}"
        )
        self.assertEqual([grant["id"] for grant in with_overdue.data], [overdue.id, mine.id])

    def test_upcoming_view_rejects_bad_days(self):
        self.assertEqual(self.client.get("/api/grants/upcoming/?days=-1").status_code, 400)
        self.assertEqual(self.client.get("/api/grants/upcoming/?days=soon").status_code, 400)
