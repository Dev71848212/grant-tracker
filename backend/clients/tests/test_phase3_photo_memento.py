"""Phase 3 CR-3: Test grant photo filename history."""

from django.test import SimpleTestCase
from clients.grant_memento import GrantDraftEditor, EditHistory


class GrantPhotoMementoTests(SimpleTestCase):

    def test_undo_redo_restores_photo_filenames(self):
        photos = ["front.jpg", "back.jpg"]

        editor = GrantDraftEditor(
            grant_title="Community Grant",
            photo_filenames=photos,
        )

        history = EditHistory(editor)

        # Save the original grant.
        history.checkpoint()

        # Changing the original list must not change history.
        photos.append("extra.jpg")

        # The user replaces one photo.
        editor.edit(
            photo_filenames=["front.jpg", "updated.jpg"]
        )

        # Undo should restore the original two photos.
        self.assertTrue(history.undo())
        self.assertEqual(
            tuple(editor.photo_filenames),
            ("front.jpg", "back.jpg"),
        )

        # Redo should restore the edited photos.
        self.assertTrue(history.redo())
        self.assertEqual(
            tuple(editor.photo_filenames),
            ("front.jpg", "updated.jpg"),
        )

    def test_restore_copies_photo_list_from_database(self):
        from dataclasses import replace

        editor = GrantDraftEditor()
        filenames = ["original.jpg"]

        # Simulate a revision loaded from JSON storage.
        saved = replace(
            editor.save(),
            photo_filenames=filenames,
        )

        editor.restore(saved)

        # Changes to the source list must not affect the editor.
        filenames.append("unexpected.jpg")

        self.assertEqual(
            editor.photo_filenames,
            ("original.jpg",),
        )
        self.assertIsInstance(editor.photo_filenames, tuple)
