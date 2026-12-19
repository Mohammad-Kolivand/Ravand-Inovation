from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import TestCase

from rest_framework.test import APIClient, APIRequestFactory

from apps.accounts.roles import get_role_group_name
from apps.pages.views import (
    PageSectionListCreateView,
    PageSectionDetailView,
)
from apps.pages.serializers import (
    PageSectionSerializer,
    PageSectionCreateUpdateSerializer,
)


User = get_user_model()


class RavandRBACAPITests(TestCase):

    @classmethod
    def setUpTestData(cls):
        call_command("sync_roles", verbosity=0)

        cls.users = {}

        for role in [
            "Administrator",
            "Content Manager",
            "Product Manager",
            "SEO Manager",
        ]:
            username = f"test_{role.lower().replace(' ', '_')}"

            user = User.objects.create_user(
                username=username,
                email=f"{username}@example.test",
                password="test-password-123",
            )

            group = Group.objects.get(
                name=get_role_group_name(role)
            )

            user.groups.add(group)
            cls.users[role] = user

        cls.no_role_user = User.objects.create_user(
            username="test_no_role",
            email="test_no_role@example.test",
            password="test-password-123",
        )

    def setUp(self):
        self.client = APIClient()

    def authenticate_as(self, role):
        self.client.force_authenticate(
            user=self.users[role]
        )

    def test_public_content_endpoints_are_accessible(self):
        endpoints = [
            "/api/v1/products/",
            "/api/v1/pages/",
            "/api/v1/tags/",
        ]

        for endpoint in endpoints:
            with self.subTest(endpoint=endpoint):
                response = self.client.get(endpoint)
                self.assertEqual(response.status_code, 200)

    def test_content_manager_cannot_create_products(self):
        self.authenticate_as("Content Manager")

        response = self.client.post(
            "/api/v1/products/",
            {},
            format="json",
        )

        self.assertEqual(response.status_code, 403)

    def test_product_manager_cannot_create_pages(self):
        self.authenticate_as("Product Manager")

        response = self.client.post(
            "/api/v1/pages/",
            {},
            format="json",
        )

        self.assertEqual(response.status_code, 403)

    def test_seo_manager_cannot_modify_products(self):
        self.authenticate_as("SEO Manager")

        response = self.client.post(
            "/api/v1/products/",
            {},
            format="json",
        )

        self.assertEqual(response.status_code, 403)

    def test_seo_manager_can_access_seo_settings(self):
        self.authenticate_as("SEO Manager")

        response = self.client.get("/api/v1/seo/")

        self.assertEqual(response.status_code, 200)

    def test_user_without_role_cannot_create_pages(self):
        self.client.force_authenticate(
            user=self.no_role_user
        )

        response = self.client.post(
            "/api/v1/pages/",
            {},
            format="json",
        )

        self.assertEqual(response.status_code, 403)

    def test_administrator_role_can_access_user_management(self):
        self.authenticate_as("Administrator")

        response = self.client.get("/api/v1/auth/users/")

        self.assertEqual(response.status_code, 200)

    def test_administrator_role_can_access_media_management(self):
        self.authenticate_as("Administrator")

        response = self.client.get("/api/v1/media/")

        self.assertEqual(response.status_code, 200)

    def test_page_section_list_uses_write_serializer_for_post(self):
        view = PageSectionListCreateView()
        request = APIRequestFactory().post("/api/v1/pages/sections/")
        view.request = request

        self.assertIs(
            view.get_serializer_class(),
            PageSectionCreateUpdateSerializer,
        )

    def test_page_section_list_uses_read_serializer_for_get(self):
        view = PageSectionListCreateView()
        request = APIRequestFactory().get("/api/v1/pages/sections/")
        view.request = request

        self.assertIs(
            view.get_serializer_class(),
            PageSectionSerializer,
        )

    def test_page_section_detail_uses_write_serializer_for_patch(self):
        view = PageSectionDetailView()
        request = APIRequestFactory().patch(
            "/api/v1/pages/sections/00000000-0000-0000-0000-000000000001/"
        )
        view.request = request

        self.assertIs(
            view.get_serializer_class(),
            PageSectionCreateUpdateSerializer,
        )

    def test_page_section_detail_uses_read_serializer_for_get(self):
        view = PageSectionDetailView()
        request = APIRequestFactory().get(
            "/api/v1/pages/sections/00000000-0000-0000-0000-000000000001/"
        )
        view.request = request

        self.assertIs(
            view.get_serializer_class(),
            PageSectionSerializer,
        )
