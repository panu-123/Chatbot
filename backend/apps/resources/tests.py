from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from .models import Resource, ResourceStorageReference, ResourceTag, StorageLocation


User = get_user_model()

ATL_VIDEO_RESOURCES = (
    {
        "title": "All About ATL Compliance",
        "original_source": "https://www.youtube.com/watch?v=fNFdUVxg-zo",
        "language": Resource.Language.ENGLISH,
        "tags": ["ATL Videos", "compliance", "guidelines"],
    },
    {
        "title": "ATL UC Portal - Tutorial (English)",
        "original_source": "https://www.youtube.com/watch?v=UUNBnK7xtlc",
        "language": Resource.Language.ENGLISH,
        "tags": ["ATL Videos", "UC Portal", "tutorial", "English"],
    },
    {
        "title": "ATL UC Portal - Tutorial (Hindi)",
        "original_source": "https://www.youtube.com/watch?v=8woQZ5A7T6c&t=29s",
        "language": Resource.Language.HINDI,
        "tags": ["ATL Videos", "UC Portal", "tutorial", "Hindi"],
    },
    {
        "title": "ATL Dashboard – Tutorial",
        "original_source": "https://www.youtube.com/watch?v=7VqU-HJwj2w&t=181s",
        "language": Resource.Language.ENGLISH,
        "tags": ["ATL Videos", "dashboard", "tutorial"],
    },
    {
        "title": "ATL Query Resolution Portal–Tutorial",
        "original_source": "https://www.youtube.com/watch?v=97BZoIpv_Tc",
        "language": Resource.Language.ENGLISH,
        "tags": ["ATL Videos", "query resolution", "portal", "tutorial"],
    },
    {
        "title": "How to Integrate ATL into school curriculum?",
        "original_source": "https://www.youtube.com/watch?v=S4LPWrH1dHA",
        "language": Resource.Language.ENGLISH,
        "tags": ["ATL Videos", "curriculum", "school integration"],
    },
    {
        "title": "How to manage an ATL?",
        "original_source": "https://www.youtube.com/watch?v=K4qkCe6TAjo",
        "language": Resource.Language.ENGLISH,
        "tags": ["ATL Videos", "management", "school"],
    },
)


class ResourceApiTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.employee = User.objects.create_user(
            email="employee@example.org",
            password="Resource-passphrase!47",
            first_name="Resource",
            last_name="Manager",
            account_type=User.AccountType.EMPLOYEE,
        )
        self.teacher = User.objects.create_user(
            email="teacher@example.org",
            password="Resource-passphrase!47",
            first_name="Asha",
            last_name="Patil",
            account_type=User.AccountType.TEACHER,
        )
        self.student = User.objects.create_user(
            email="student@example.org",
            password="Resource-passphrase!47",
            first_name="Ravi",
            last_name="Shah",
            account_type=User.AccountType.STUDENT,
        )
        self.local_storage = StorageLocation.objects.create(
            name="Local archive",
            backend_type=StorageLocation.BackendType.LOCAL,
            location_uri="file:///srv/atalbot/resources",
        )
        self.object_storage = StorageLocation.objects.create(
            name="Object archive",
            backend_type=StorageLocation.BackendType.S3_COMPATIBLE,
            location_uri="s3://atalbot-resources",
        )

    def resource_data(self, **overrides):
        data = {
            "title": "AIM mathematics guide",
            "description": "A sample resource description.",
            "resource_type": Resource.ResourceType.PDF,
            "language": Resource.Language.ENGLISH,
            "category": "AIM",
            "tags": ["mathematics", "teacher"],
            "original_source": "https://example.org/aim-guide",
        }
        data.update(overrides)
        return data

    def create_resource(self, **overrides):
        data = self.resource_data(**overrides)
        tag_names = data.pop("tags")
        resource = Resource.objects.create(
            created_by=self.employee,
            **data,
        )
        resource.tags.set(
            [
                ResourceTag.objects.get_or_create(name=tag_name)[0]
                for tag_name in tag_names
            ]
        )
        return resource

    def test_employee_creates_resource_with_multiple_storage_references(self):
        self.client.force_authenticate(self.employee)
        data = self.resource_data(
            storage_references=[
                {
                    "storage_location": self.local_storage.pk,
                    "object_key": "aim/mathematics-guide.pdf",
                },
                {
                    "storage_location": self.object_storage.pk,
                    "object_key": "aim/mathematics-guide.pdf",
                },
            ]
        )

        response = self.client.post(
            reverse("resource-list"),
            data,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        resource = Resource.objects.get(pk=response.data["id"])
        self.assertEqual(resource.created_by, self.employee)
        self.assertEqual(resource.tags.count(), 2)
        self.assertEqual(resource.storage_references.count(), 2)
        self.assertEqual(len(response.data["storage_references"]), 2)
        self.assertEqual(ResourceStorageReference.objects.count(), 2)

    def test_teachers_and_students_can_read_but_cannot_create_or_update(self):
        resource = self.create_resource()
        detail_url = reverse("resource-detail", args=[resource.pk])

        for user in (self.teacher, self.student):
            with self.subTest(account_type=user.account_type):
                self.client.force_authenticate(user)
                self.assertEqual(
                    self.client.get(reverse("resource-list")).status_code,
                    status.HTTP_200_OK,
                )
                self.assertEqual(
                    self.client.get(detail_url).status_code,
                    status.HTTP_200_OK,
                )
                self.assertEqual(
                    self.client.post(
                        reverse("resource-list"),
                        self.resource_data(title="Unauthorized"),
                        format="json",
                    ).status_code,
                    status.HTTP_403_FORBIDDEN,
                )
                self.assertEqual(
                    self.client.patch(
                        detail_url,
                        {"title": "Unauthorized"},
                        format="json",
                    ).status_code,
                    status.HTTP_403_FORBIDDEN,
                )

        resource.refresh_from_db()
        self.assertEqual(resource.title, "AIM mathematics guide")

    def test_employee_can_update_and_deactivate_resource(self):
        resource = self.create_resource()
        self.client.force_authenticate(self.employee)

        update_response = self.client.patch(
            reverse("resource-detail", args=[resource.pk]),
            {"title": "Updated guide"},
            format="json",
        )
        deactivate_response = self.client.post(
            reverse("resource-deactivate", args=[resource.pk]),
            {},
            format="json",
        )

        resource.refresh_from_db()
        self.assertEqual(update_response.status_code, status.HTTP_200_OK)
        self.assertEqual(deactivate_response.status_code, status.HTTP_200_OK)
        self.assertEqual(resource.title, "Updated guide")
        self.assertFalse(resource.is_active)

        self.client.force_authenticate(self.teacher)
        self.assertEqual(
            self.client.get(reverse("resource-list")).data["count"],
            0,
        )

    def test_filters_by_type_language_category_and_search(self):
        matched = self.create_resource(
            title="Marathi science notes",
            resource_type=Resource.ResourceType.PDF,
            language=Resource.Language.MARATHI,
            category="Science",
        )
        matched.tags.add(ResourceTag.objects.create(name="environment"))
        self.create_resource(
            title="English video",
            resource_type=Resource.ResourceType.VIDEO,
            language=Resource.Language.ENGLISH,
            category="Science",
        )
        self.client.force_authenticate(self.teacher)

        response = self.client.get(
            reverse("resource-list"),
            {
                "resource_type": Resource.ResourceType.PDF,
                "language": Resource.Language.MARATHI,
                "category": "science",
                "search": "environment",
            },
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["id"], matched.pk)

    def test_registers_and_retrieves_seven_atl_video_resources(self):
        self.client.force_authenticate(self.employee)

        for video in ATL_VIDEO_RESOURCES:
            with self.subTest(original_source=video["original_source"]):
                response = self.client.post(
                    reverse("resource-list"),
                    {
                        "title": video["title"],
                        "description": "",
                        "resource_type": Resource.ResourceType.VIDEO,
                        "language": video["language"],
                        "category": "ATL Videos",
                        "tags": video["tags"],
                        "original_source": video["original_source"],
                    },
                    format="json",
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_201_CREATED,
                    response.data,
                )
                detail_response = self.client.get(
                    reverse("resource-detail", args=[response.data["id"]])
                )

                self.assertEqual(detail_response.status_code, status.HTTP_200_OK)
                self.assertEqual(detail_response.data["title"], video["title"])
                self.assertEqual(
                    detail_response.data["resource_type"],
                    Resource.ResourceType.VIDEO,
                )
                self.assertEqual(detail_response.data["category"], "ATL Videos")
                self.assertEqual(
                    detail_response.data["original_source"],
                    video["original_source"],
                )
                self.assertCountEqual(detail_response.data["tags"], video["tags"])

        self.assertEqual(
            Resource.objects.filter(
                resource_type=Resource.ResourceType.VIDEO,
                category="ATL Videos",
            ).count(),
            len(ATL_VIDEO_RESOURCES),
        )

    def test_storage_locations_are_employee_managed(self):
        self.client.force_authenticate(self.student)
        denied = self.client.get(reverse("storage-location-list"))
        self.assertEqual(denied.status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(self.employee)
        response = self.client.post(
            reverse("storage-location-list"),
            {
                "name": "Secondary local store",
                "backend_type": StorageLocation.BackendType.LOCAL,
                "location_uri": "file:///srv/atalbot/secondary",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            StorageLocation.objects.filter(name="Secondary local store").exists()
        )

    def test_anonymous_users_cannot_read_or_create_resources(self):
        resource = self.create_resource()
        resource_list_url = reverse("resource-list")
        resource_detail_url = reverse("resource-detail", args=[resource.pk])
        storage_list_url = reverse("storage-location-list")
        storage_detail_url = reverse(
            "storage-location-detail",
            args=[self.local_storage.pk],
        )
        requests = (
            self.client.get(resource_list_url),
            self.client.get(resource_detail_url),
            self.client.post(
                resource_list_url,
                self.resource_data(),
                format="json",
            ),
            self.client.patch(
                resource_detail_url,
                {"title": "Anonymous update"},
                format="json",
            ),
            self.client.post(
                reverse("resource-deactivate", args=[resource.pk]),
                {},
                format="json",
            ),
            self.client.get(storage_list_url),
            self.client.get(storage_detail_url),
            self.client.post(
                storage_list_url,
                {
                    "name": "Anonymous storage",
                    "backend_type": StorageLocation.BackendType.LOCAL,
                    "location_uri": "file:///srv/atalbot/anonymous",
                },
                format="json",
            ),
            self.client.patch(
                storage_detail_url,
                {"name": "Anonymous update"},
                format="json",
            ),
        )

        self.assertEqual(
            [response.status_code for response in requests],
            [status.HTTP_403_FORBIDDEN] * len(requests),
        )

    def test_superusers_can_manage_resources_and_storage_locations(self):
        superuser = User.objects.create_superuser(
            email="superuser@example.org",
            password="Resource-passphrase!47",
            first_name="Site",
            last_name="Administrator",
            account_type=User.AccountType.STUDENT,
        )
        resource = self.create_resource()
        self.client.force_authenticate(superuser)

        self.assertEqual(
            self.client.get(reverse("resource-list")).status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            self.client.get(
                reverse("resource-detail", args=[resource.pk])
            ).status_code,
            status.HTTP_200_OK,
        )
        create_response = self.client.post(
            reverse("resource-list"),
            self.resource_data(title="Superuser-created resource"),
            format="json",
        )
        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)

        update_response = self.client.patch(
            reverse("resource-detail", args=[resource.pk]),
            {"title": "Superuser-updated resource"},
            format="json",
        )
        deactivate_response = self.client.post(
            reverse("resource-deactivate", args=[resource.pk]),
            {},
            format="json",
        )
        self.assertEqual(update_response.status_code, status.HTTP_200_OK)
        self.assertEqual(deactivate_response.status_code, status.HTTP_200_OK)

        storage_list_url = reverse("storage-location-list")
        storage_detail_url = reverse(
            "storage-location-detail",
            args=[self.local_storage.pk],
        )
        self.assertEqual(
            self.client.get(storage_list_url).status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            self.client.get(storage_detail_url).status_code,
            status.HTTP_200_OK,
        )
        storage_create_response = self.client.post(
            storage_list_url,
            {
                "name": "Superuser storage",
                "backend_type": StorageLocation.BackendType.LOCAL,
                "location_uri": "file:///srv/atalbot/superuser",
            },
            format="json",
        )
        self.assertEqual(
            storage_create_response.status_code,
            status.HTTP_201_CREATED,
        )
        storage_update_response = self.client.patch(
            storage_detail_url,
            {"name": "Superuser-updated storage"},
            format="json",
        )
        self.assertEqual(
            storage_update_response.status_code,
            status.HTTP_200_OK,
        )

    def test_inactive_employee_cannot_access_resources_or_storage_locations(self):
        inactive_employee = User.objects.create_user(
            email="inactive-employee@example.org",
            password="Resource-passphrase!47",
            first_name="Inactive",
            last_name="Manager",
            account_type=User.AccountType.EMPLOYEE,
            is_active=False,
        )
        resource = self.create_resource()
        resource_list_url = reverse("resource-list")
        resource_detail_url = reverse("resource-detail", args=[resource.pk])
        deactivate_url = reverse("resource-deactivate", args=[resource.pk])
        storage_list_url = reverse("storage-location-list")
        storage_detail_url = reverse(
            "storage-location-detail",
            args=[self.local_storage.pk],
        )
        self.client.force_authenticate(inactive_employee)

        requests = (
            self.client.get(resource_list_url),
            self.client.get(resource_detail_url),
            self.client.post(
                resource_list_url,
                self.resource_data(title="Unauthorized"),
                format="json",
            ),
            self.client.patch(
                resource_detail_url,
                {"title": "Unauthorized"},
                format="json",
            ),
            self.client.post(deactivate_url, {}, format="json"),
            self.client.get(storage_list_url),
            self.client.get(storage_detail_url),
            self.client.post(
                storage_list_url,
                {
                    "name": "Unauthorized storage",
                    "backend_type": StorageLocation.BackendType.LOCAL,
                    "location_uri": "file:///srv/atalbot/unauthorized",
                },
                format="json",
            ),
            self.client.patch(
                storage_detail_url,
                {"name": "Unauthorized update"},
                format="json",
            ),
        )

        self.assertEqual(
            [response.status_code for response in requests],
            [status.HTTP_403_FORBIDDEN] * len(requests),
        )
