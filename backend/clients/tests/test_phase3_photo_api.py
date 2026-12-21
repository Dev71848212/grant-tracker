"""CR-3: Test photo Undo/Redo through the Django API."""

from rest_framework.test import APITestCase
from clients.models import GrantDraft
from .helpers import make_client, grant_payload


class GrantPhotoAPITests(APITestCase):

    def test_photo_list_survives_save_undo_redo(self):
        client = make_client()
        original = ["front.jpg", "back.jpg"]

        # Create a grant with two photo filenames.
        created = self.client.post(
            "/api/grants/",
            grant_payload(
                client.id,
                photo_filenames=original,
            ),
            format="json",
        )
        self.assertEqual(created.status_code, 201)
        self.assertEqual(
            created.data.get("photo_filenames"),
            original,
        )

        url = f"/api/grants/{created.data['id']}/"

        # Replace one filename.
        edited = ["front.jpg", "updated.jpg"]
        changed = self.client.patch(
            url,
            {"photo_filenames": edited},
            format="json",
        )
        self.assertEqual(changed.status_code, 200)
        self.assertEqual(
            changed.data["photo_filenames"],
            edited,
        )

        # Undo should restore the original list.
        undone = self.client.post(url + "undo/")
        self.assertEqual(undone.status_code, 200)
        self.assertEqual(
            undone.data["photo_filenames"],
            original,
        )

        # Redo should restore the edited list.
        redone = self.client.post(url + "redo/")
        self.assertEqual(redone.status_code, 200)
        self.assertEqual(
            redone.data["photo_filenames"],
            edited,
        )

        # Verify the edited list was saved in SQLite.
        grant = GrantDraft.objects.get(
            pk=created.data["id"]
        )
        self.assertEqual(grant.photo_filenames, edited)
