from datetime import date

from django.test import TestCase

from clients.grant_history import PersistentEditHistory
from clients.grant_memento import GrantDraftEditor
from clients.models import ClientProfile, GrantDraft
from clients.serializers import GrantDraftSerializer


class PersistentHistoryTests(TestCase):
    def setUp(self):
        self.grant = GrantDraft.objects.create(
            client=ClientProfile.objects.create(organization_name="Community"),
            grant_title="0",
            photo_filenames=["front.jpg", "back.jpg"],
            deadline=date(2027, 4, 5),
        )

    def edit(self, **changes):
        serializer = GrantDraftSerializer(self.grant, data=changes, partial=True)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        serializer.save()

    def test_newest_twenty_round_trip_in_order(self):
        history = PersistentEditHistory(self.grant)
        for number in range(1, 24):
            self.edit(grant_title=str(number))
        self.assertEqual(self.grant.revisions.filter(stack="undo").count(), 20)
        for number in range(22, 2, -1):
            self.assertTrue(history.undo())
            self.assertEqual(self.grant.grant_title, str(number))
        self.assertFalse(history.undo())
        self.assertEqual(self.grant.revisions.filter(stack="redo").count(), 20)
        for number in range(4, 24):
            self.assertTrue(history.redo())
            self.assertEqual(self.grant.grant_title, str(number))
        self.assertFalse(history.redo())

    def test_undo_prunes_oldest_redo_when_legacy_stack_is_full(self):
        self.edit(grant_title="new")
        payload = GrantDraftEditor.serialize_grant(self.grant)
        for _ in range(20):
            self.grant.revisions.create(stack="redo", snapshot=payload)
        oldest = self.grant.revisions.order_by("id").filter(stack="redo").first()
        self.assertTrue(PersistentEditHistory(self.grant).undo())
        self.assertEqual(self.grant.revisions.filter(stack="redo").count(), 20)
        self.assertFalse(self.grant.revisions.filter(pk=oldest.pk).exists())

    def test_restart_with_fresh_model_and_caretaker_restores_photos_and_deadline(self):
        self.edit(photo_filenames=["new.jpg"], deadline=None)
        pk = self.grant.pk
        del self.grant
        self.assertTrue(PersistentEditHistory(GrantDraft.objects.get(pk=pk)).undo())
        restored = GrantDraft.objects.get(pk=pk)
        self.assertEqual(restored.photo_filenames, ["front.jpg", "back.jpg"])
        self.assertEqual(restored.deadline, date(2027, 4, 5))
        self.assertTrue(PersistentEditHistory(restored).redo())
        restored.refresh_from_db()
        self.assertEqual(restored.photo_filenames, ["new.jpg"])
        self.assertIsNone(restored.deadline)

    def test_only_a_real_edit_discards_redo(self):
        self.edit(grant_title="first")
        history = PersistentEditHistory(self.grant)
        self.assertTrue(history.undo())
        self.edit(grant_title="0")
        self.assertTrue(history.redo())
        self.assertTrue(history.undo())
        self.edit(grant_title="second")
        self.assertFalse(history.redo())

    def test_empty_stack_api_errors(self):
        for action in ("undo", "redo"):
            response = self.client.post(f"/api/grants/{self.grant.pk}/{action}/")
            self.assertEqual(response.status_code, 400)
            self.assertEqual(response.json(), {"detail": f"Nothing to {action}."})
