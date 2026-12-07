"""Tests for saving grant revisions using Memento."""

from django.test import TestCase

from clients.models import ClientProfile, GrantDraft, GrantRevision
from clients.serializers import GrantDraftSerializer


class GrantRevisionTests(TestCase):

    def test_updating_grant_saves_previous_version(self):
        client = ClientProfile.objects.create(
            organization_name="Test Nonprofit",
            organization_type="nonprofit",
            mission="Help families",
            target_population="Local families",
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

        serializer = GrantDraftSerializer(
            grant,
            data={"budget_summary": "$8,000"},
            partial=True,
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)
        serializer.save()

        grant.refresh_from_db()

        self.assertEqual(grant.budget_summary, "$8,000")
        self.assertEqual(GrantRevision.objects.count(), 1)

        revision = GrantRevision.objects.get(grant=grant)

        self.assertEqual(
            revision.snapshot["budget_summary"],
            "$5,000",
        )
        self.assertEqual(
            revision.snapshot["grant_title"],
            "Community Grant",
        )
