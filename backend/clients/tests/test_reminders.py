"""TC-52: automated in-app reminders for deadlines within 7 days."""

from rest_framework.test import APITestCase

from clients.models import GrantDraft

from .helpers import in_days, make_client, make_grant


class DeadlineReminderTests(APITestCase):
    def setUp(self):
        self.profile = make_client()

    def reminder_ids(self, query=""):
        response = self.client.get(f"/api/reminders/{query}")
        self.assertEqual(response.status_code, 200)
        return [item["grant"] for item in response.data["reminders"]]

    def test_only_unsubmitted_grants_due_within_seven_days(self):
        today = make_grant(self.profile, grant_title="Today", deadline=in_days(0))
        edge = make_grant(self.profile, grant_title="Edge", deadline=in_days(7))
        researching = make_grant(
            self.profile, grant_title="Researching", deadline=in_days(3), status=GrantDraft.STATUS_RESEARCHING
        )
        make_grant(self.profile, grant_title="Too far", deadline=in_days(8))
        make_grant(self.profile, grant_title="Submitted", deadline=in_days(2), status=GrantDraft.STATUS_SUBMITTED)
        make_grant(self.profile, grant_title="Awarded", deadline=in_days(2), status=GrantDraft.STATUS_AWARDED)
        make_grant(self.profile, grant_title="No deadline")

        self.assertEqual(self.reminder_ids(), [today.id, researching.id, edge.id])

    def test_reminder_names_the_grant_and_deadline(self):
        grant = make_grant(self.profile, grant_title="Arts Access Fund", deadline=in_days(4))
        response = self.client.get("/api/reminders/")
        reminder = response.data["reminders"][0]

        self.assertEqual(response.data["window_days"], 7)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(reminder["grant"], grant.id)
        self.assertEqual(reminder["deadline"], in_days(4).isoformat())
        self.assertEqual(reminder["days_until_deadline"], 4)
        self.assertIn("Arts Access Fund", reminder["message"])
        self.assertIn("4 day", reminder["message"])
        self.assertEqual(reminder["level"], "upcoming")

    def test_overdue_and_due_today_levels(self):
        make_grant(self.profile, grant_title="Late", deadline=in_days(-2))
        make_grant(self.profile, grant_title="Now", deadline=in_days(0))
        levels = [r["level"] for r in self.client.get("/api/reminders/").data["reminders"]]
        self.assertEqual(levels, ["overdue", "urgent"])

    def test_client_filter(self):
        other_profile = make_client(organization_name="Other Org")
        mine = make_grant(self.profile, deadline=in_days(1))
        make_grant(other_profile, deadline=in_days(1))
        self.assertEqual(self.reminder_ids(f"?client={self.profile.id}"), [mine.id])
