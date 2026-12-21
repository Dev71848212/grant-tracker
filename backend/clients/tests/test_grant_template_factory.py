"""Factory Method tests for organization-specific templates."""
from django.test import SimpleTestCase
from rest_framework.test import APIClient
from clients.grant_template_factory import (
    get_template_creator, NonprofitTemplateCreator,
    StudentTemplateCreator, CommunityTemplateCreator,
)


class GrantTemplateFactoryTests(SimpleTestCase):
    def test_factory_selects_correct_creator(self):
        self.assertIsInstance(get_template_creator("nonprofit"), NonprofitTemplateCreator)
        self.assertIsInstance(get_template_creator("student"), StudentTemplateCreator)
        self.assertIsInstance(get_template_creator("community"), CommunityTemplateCreator)

    def test_organization_types_have_different_guidance(self):
        a = get_template_creator("nonprofit").create_template()
        b = get_template_creator("student").create_template()
        self.assertNotEqual(a.problem_hint, b.problem_hint)
        self.assertEqual(a.organization_type, "nonprofit")
        self.assertEqual(b.organization_type, "student")

    def test_rejects_unknown_organization_type(self):
        with self.assertRaises(ValueError):
            get_template_creator("unknown")

    def test_api_returns_student_template(self):
        response = APIClient().get("/api/grant-template/", {"organization_type": "student"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["organization_type"], "student")

    def test_api_rejects_unknown_type(self):
        response = APIClient().get("/api/grant-template/", {"organization_type": "bad"})
        self.assertEqual(response.status_code, 400)
