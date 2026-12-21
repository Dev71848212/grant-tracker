"""CR-3: Test photo Undo/Redo through the Django API."""

from rest_framework.test import APITestCase
from clients.models import GrantDraft
from .helpers import make_client, make_grant, grant_payload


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

    def test_photo_filenames_must_be_a_list_of_names(self):
        grant = make_grant(make_client(), photo_filenames=["front.jpg"])
        url = f"/api/grants/{grant.id}/"
        for bad in ["a.jpg", 5, {"name": "a.jpg"}, [None], [["a.jpg"]], [""], None]:
            with self.subTest(value=bad):
                response = self.client.patch(
                    url, {"photo_filenames": bad}, format="json"
                )
                self.assertEqual(response.status_code, 400)
        grant.refresh_from_db()
        self.assertEqual(grant.photo_filenames, ["front.jpg"])

    def test_undo_restores_order_duplicates_and_empty_list(self):
        grant = make_grant(make_client())
        url = f"/api/grants/{grant.id}/"
        versions = [[], ["b.jpg", "a.jpg", "b.jpg"], ["a.jpg", "b.jpg"]]
        for names in versions[1:]:
            response = self.client.patch(
                url, {"photo_filenames": names}, format="json"
            )
            self.assertEqual(response.status_code, 200)
        for expected in reversed(versions[:-1]):
            undone = self.client.post(url + "undo/")
            self.assertEqual(undone.data["photo_filenames"], expected)

    def test_full_update_without_photos_keeps_them(self):
        profile = make_client()
        grant = make_grant(profile, photo_filenames=["front.jpg"])
        response = self.client.put(
            f"/api/grants/{grant.id}/", grant_payload(profile.id), format="json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["photo_filenames"], ["front.jpg"])
