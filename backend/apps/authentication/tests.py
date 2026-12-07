from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient, APITestCase


User = get_user_model()


class AuthenticationApiTests(APITestCase):
    def setUp(self):
        self.client = APIClient(enforce_csrf_checks=True)

    def csrf_headers(self):
        response = self.client.get(reverse("auth-csrf"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        return {
            "HTTP_X_CSRFTOKEN": response.cookies["csrftoken"].value,
        }

    def registration_data(
        self,
        email,
        account_type="teacher",
        password="Strong-passphrase!47",
    ):
        return {
            "email": email,
            "password": password,
            "first_name": "Asha",
            "last_name": "Patil",
            "account_type": account_type,
        }

    def create_test_user(self, email="teacher@example.org"):
        return User.objects.create_user(
            email=email,
            password="Strong-passphrase!47",
            first_name="Asha",
            last_name="Patil",
            account_type=User.AccountType.TEACHER,
        )

    def test_teacher_and_student_can_register_without_password_exposure(self):
        for account_type in (
            User.AccountType.TEACHER,
            User.AccountType.STUDENT,
        ):
            with self.subTest(account_type=account_type):
                response = self.client.post(
                    reverse("auth-register"),
                    self.registration_data(
                        "{}@example.org".format(account_type),
                        account_type=account_type,
                    ),
                    format="json",
                    **self.csrf_headers(),
                )
                self.assertEqual(response.status_code, status.HTTP_201_CREATED)
                self.assertEqual(response.data["user"]["account_type"], account_type)
                self.assertNotIn("password", response.data)
                self.assertNotIn("password", response.data["user"])

    def test_duplicate_email_registration_is_rejected(self):
        data = self.registration_data("duplicate@example.org")
        first = self.client.post(
            reverse("auth-register"),
            data,
            format="json",
            **self.csrf_headers(),
        )
        duplicate = self.client.post(
            reverse("auth-register"),
            {**data, "account_type": User.AccountType.STUDENT},
            format="json",
            **self.csrf_headers(),
        )

        self.assertEqual(first.status_code, status.HTTP_201_CREATED)
        self.assertEqual(duplicate.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", duplicate.data)

    def test_employee_public_registration_is_rejected(self):
        response = self.client.post(
            reverse("auth-register"),
            self.registration_data(
                "employee@example.org",
                account_type=User.AccountType.EMPLOYEE,
            ),
            format="json",
            **self.csrf_headers(),
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("authorized administrator", str(response.data["account_type"]))
        self.assertFalse(User.objects.filter(email="employee@example.org").exists())

    def test_employee_creation_requires_an_authorized_admin(self):
        employee_data = self.registration_data(
            "employee@example.org",
            account_type=User.AccountType.EMPLOYEE,
        )
        denied = self.client.post(
            reverse("auth-employees"),
            employee_data,
            format="json",
            **self.csrf_headers(),
        )
        self.assertEqual(denied.status_code, status.HTTP_403_FORBIDDEN)

        administrator = User.objects.create_superuser(
            email="admin@example.org",
            password="Admin-passphrase!47",
            first_name="Admin",
            last_name="User",
            account_type=User.AccountType.EMPLOYEE,
        )
        self.client.force_login(administrator)
        created = self.client.post(
            reverse("auth-employees"),
            employee_data,
            format="json",
            **self.csrf_headers(),
        )

        self.assertEqual(created.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            created.data["user"]["account_type"],
            User.AccountType.EMPLOYEE,
        )
        self.assertNotIn("password", created.data["user"])

    def test_password_validation_rejects_weak_passwords(self):
        response = self.client.post(
            reverse("auth-register"),
            self.registration_data("weak@example.org", password="123"),
            format="json",
            **self.csrf_headers(),
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", response.data)

    def test_login_accepts_correct_credentials_and_returns_safe_user_data(self):
        user = self.create_test_user()
        response = self.client.post(
            reverse("auth-login"),
            {"email": user.email, "password": "Strong-passphrase!47"},
            format="json",
            **self.csrf_headers(),
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["user"]["email"], user.email)
        self.assertNotIn("password", response.data)
        self.assertNotIn("password", response.data["user"])
        self.assertEqual(self.client.session["_auth_user_id"], str(user.pk))
        current_user = self.client.get(reverse("auth-current-user"))
        self.assertEqual(current_user.status_code, status.HTTP_200_OK)
        self.assertEqual(current_user.data["email"], user.email)
        self.assertNotIn("password", current_user.data)

    def test_login_rejects_incorrect_credentials(self):
        self.create_test_user()
        response = self.client.post(
            reverse("auth-login"),
            {"email": "teacher@example.org", "password": "incorrect"},
            format="json",
            **self.csrf_headers(),
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.data["non_field_errors"][0],
            "Invalid email or password.",
        )

    def test_logout_clears_session_and_requires_authentication(self):
        self.assertEqual(
            self.client.get(reverse("auth-current-user")).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            self.client.post(
                reverse("auth-logout"),
                {},
                format="json",
                **self.csrf_headers(),
            ).status_code,
            status.HTTP_403_FORBIDDEN,
        )

        user = self.create_test_user()
        self.client.post(
            reverse("auth-login"),
            {"email": user.email, "password": "Strong-passphrase!47"},
            format="json",
            **self.csrf_headers(),
        )
        logout_response = self.client.post(
            reverse("auth-logout"),
            {},
            format="json",
            **self.csrf_headers(),
        )

        self.assertEqual(logout_response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            self.client.get(reverse("auth-current-user")).status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_registration_requires_csrf_token(self):
        response = self.client.post(
            reverse("auth-register"),
            self.registration_data("csrf@example.org"),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertIn("CSRF verification failed", response.json()["detail"])
        self.assertFalse(User.objects.filter(email="csrf@example.org").exists())
