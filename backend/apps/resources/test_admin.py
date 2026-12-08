from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class AdminModuleVisibilityTests(TestCase):
    def setUp(self):
        admin_user = get_user_model().objects.create_superuser(
            email="admin@example.org",
            password="Admin-passphrase!47",
            first_name="Site",
            last_name="Admin",
            account_type="employee",
        )
        self.client.force_login(admin_user)

    def test_authentication_and_resources_appear_on_admin_index(self):
        response = self.client.get(reverse("admin:index"))

        self.assertContains(response, "Authentication")
        self.assertContains(response, "Resources")

    def test_custom_user_and_resource_admin_pages_load(self):
        for route_name in (
            "admin:authentication_user_changelist",
            "admin:authentication_user_add",
            "admin:resources_resource_changelist",
            "admin:resources_resourcetag_changelist",
            "admin:resources_storagelocation_changelist",
            "admin:resources_resourcestoragereference_changelist",
        ):
            with self.subTest(route_name=route_name):
                response = self.client.get(reverse(route_name))
                self.assertEqual(response.status_code, 200)

    def test_user_admin_add_form_hashes_password(self):
        response = self.client.post(
            reverse("admin:authentication_user_add"),
            {
                "email": "teacher@example.org",
                "first_name": "ATL",
                "last_name": "Teacher",
                "account_type": "teacher",
                "is_active": "on",
                "password1": "N0vember!Tinker-Strong-9724",
                "password2": "N0vember!Tinker-Strong-9724",
            },
        )

        self.assertEqual(response.status_code, 302)
        teacher = get_user_model().objects.get(email="teacher@example.org")
        self.assertTrue(teacher.check_password("N0vember!Tinker-Strong-9724"))
