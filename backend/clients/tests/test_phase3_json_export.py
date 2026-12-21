"""TC-54 CR-2: JSON export contract and client filtering."""

from datetime import date
import json

from rest_framework.test import APITestCase
from .helpers import make_client, make_grant


class GrantJSONExportTests(APITestCase):
    def test_export_scopes_to_client_and_documents_dates(self):
        first = make_client()
        second = make_client(organization_name="Another Organization")
        included = make_grant(
            first,
            grant_title="Included Grant",
            deadline=date(2027, 1, 15),
            photo_filenames=["first.jpg", "second.jpg"],
        )
        make_grant(second, grant_title="Must Not Export")

        response = self.client.get(f"/api/grants/export/?client={first.id}")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response["Content-Type"].startswith("application/json"))
        payload = json.loads(response.content)
        self.assertEqual(payload["schema_version"], 1)
        self.assertEqual(payload["client"], first.id)
        self.assertEqual(payload["count"], 1)
        self.assertEqual(len(payload["grants"]), 1)

        exported = payload["grants"][0]
        self.assertEqual(exported["id"], included.id)
        self.assertEqual(exported["grant_title"], "Included Grant")
        self.assertEqual(exported["deadline"], "2027-01-15")
        self.assertEqual(exported["photo_filenames"], ["first.jpg", "second.jpg"])
        self.assertIn("T", exported["created_at"])
        self.assertIn("T", exported["updated_at"])
        self.assertNotIn("contact_email", exported)
        self.assertNotIn("revisions", exported)

    def test_export_empty_existing_client(self):
        client = make_client()
        response = self.client.get(f"/api/grants/export/?client={client.id}")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(json.loads(response.content)["grants"], [])
        self.assertEqual(json.loads(response.content)["count"], 0)

    def test_export_requires_client(self):
        for path in ["/api/grants/export/", "/api/grants/export/?client=abc", "/api/grants/export/?client=0"]:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 400)

    def test_export_unknown_client_is_404(self):
        response = self.client.get("/api/grants/export/?client=999999")
        self.assertEqual(response.status_code, 404)
