"""IR1 (TC-17) and IR2 (TC-18): client profiles and organization types."""

from rest_framework import status
from rest_framework.test import APITestCase

from clients.models import ClientProfile

from .helpers import make_client, profile_payload


class ClientProfileTests(APITestCase):
    def test_create_and_retrieve_profile(self):
        response = self.client.post("/api/clients/", profile_payload(), format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        profile_id = response.data["id"]
        fetched = self.client.get(f"/api/clients/{profile_id}/")
        self.assertEqual(fetched.status_code, status.HTTP_200_OK)
        for field, value in profile_payload().items():
            self.assertEqual(fetched.data[field], value)
        self.assertEqual(fetched.data["organization_type_display"], "Youth Program")

    def test_every_organization_type_is_accepted(self):
        for value, _label in ClientProfile.ORGANIZATION_TYPES:
            with self.subTest(organization_type=value):
                response = self.client.post(
                    "/api/clients/",
                    profile_payload(organization_type=value),
                    format="json",
                )
                self.assertEqual(response.status_code, status.HTTP_201_CREATED)
                self.assertEqual(response.data["organization_type"], value)

    def test_unknown_organization_type_is_rejected(self):
        response = self.client.post(
            "/api/clients/", profile_payload(organization_type="corporation"), format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("organization_type", response.data)

    def test_required_fields_and_email_are_validated(self):
        response = self.client.post(
            "/api/clients/",
            profile_payload(organization_name="", contact_email="not-an-email"),
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("organization_name", response.data)
        self.assertIn("contact_email", response.data)

    def test_profile_list_is_sorted_by_name(self):
        make_client(organization_name="Zeta Arts")
        make_client(organization_name="Alpha Food Bank")
        response = self.client.get("/api/clients/")
        names = [profile["organization_name"] for profile in response.data]
        self.assertEqual(names, ["Alpha Food Bank", "Zeta Arts"])

    def test_profile_can_be_updated(self):
        profile = make_client()
        response = self.client.patch(
            f"/api/clients/{profile.id}/", {"organization_type": "education"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        profile.refresh_from_db()
        self.assertEqual(profile.organization_type, "education")
