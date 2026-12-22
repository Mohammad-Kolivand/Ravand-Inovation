from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient, APIRequestFactory

from apps.accounts.roles import get_role_group_name
from apps.pages.views import PageSectionListCreateView, PageSectionDetailView
from apps.pages.serializers import PageSectionSerializer, PageSectionCreateUpdateSerializer

User = get_user_model()


class RavandRBACAPITests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("sync_roles", verbosity=0)
        cls.users = {}
        for role in ["Director", "Content Admin", "HR Manager"]:
            username = "test_" + role.lower().replace(" ", "_")
            if role == "Director":
                user = User.objects.create_superuser(
                    username=username,
                    email=f"{username}@example.test",
                    password="test-password-123",
                )
            else:
                user = User.objects.create_user(
                    username=username,
                    email=f"{username}@example.test",
                    password="test-password-123",
                )
                group = Group.objects.get(name=get_role_group_name(role))
                user.groups.add(group)
            cls.users[role] = user
        cls.no_role_user = User.objects.create_user(username="test_no_role", email="test_no_role@example.test", password="test-password-123")

    def setUp(self):
        self.client = APIClient()

    def authenticate_as(self, role):
        self.client.force_authenticate(user=self.users[role])

    def test_public_content_endpoints_are_accessible(self):
        for endpoint in ["/api/v1/products/", "/api/v1/pages/", "/api/v1/tags/", "/api/v1/articles/"]:
            with self.subTest(endpoint=endpoint):
                self.assertEqual(self.client.get(endpoint).status_code, 200)

    def test_content_admin_can_access_content_management(self):
        self.authenticate_as("Content Admin")
        self.assertNotEqual(self.client.post("/api/v1/products/", {}, format="json").status_code, 403)
        self.assertNotEqual(self.client.post("/api/v1/pages/", {}, format="json").status_code, 403)
        self.assertEqual(self.client.get("/api/v1/seo/").status_code, 200)

    def test_content_admin_cannot_manage_users_or_recruitment(self):
        self.authenticate_as("Content Admin")
        self.assertEqual(self.client.get("/api/v1/auth/users/").status_code, 403)
        self.assertEqual(self.client.get("/api/v1/careers/admin/applications/").status_code, 403)

    def test_hr_can_access_recruitment_but_not_content_management(self):
        self.authenticate_as("HR Manager")
        self.assertEqual(self.client.get("/api/v1/careers/admin/applications/").status_code, 200)
        self.assertEqual(self.client.get("/api/v1/contact/hr/consultations/").status_code, 200)
        self.assertEqual(self.client.post("/api/v1/products/", {}, format="json").status_code, 403)
        self.assertEqual(self.client.get("/api/v1/auth/users/").status_code, 403)

    def test_director_can_manage_users_and_media(self):
        self.authenticate_as("Director")
        self.assertEqual(self.client.get("/api/v1/auth/users/").status_code, 200)
        self.assertEqual(self.client.get("/api/v1/media/").status_code, 200)

    def test_user_without_role_cannot_create_pages(self):
        self.client.force_authenticate(user=self.no_role_user)
        self.assertEqual(self.client.post("/api/v1/pages/", {}, format="json").status_code, 403)

    def test_page_section_list_uses_write_serializer_for_post(self):
        view = PageSectionListCreateView()
        view.request = APIRequestFactory().post("/api/v1/pages/sections/")
        self.assertIs(view.get_serializer_class(), PageSectionCreateUpdateSerializer)

    def test_page_section_list_uses_read_serializer_for_get(self):
        view = PageSectionListCreateView()
        view.request = APIRequestFactory().get("/api/v1/pages/sections/")
        self.assertIs(view.get_serializer_class(), PageSectionSerializer)

    def test_page_section_detail_uses_write_serializer_for_patch(self):
        view = PageSectionDetailView()
        view.request = APIRequestFactory().patch("/api/v1/pages/sections/00000000-0000-0000-0000-000000000001/")
        self.assertIs(view.get_serializer_class(), PageSectionCreateUpdateSerializer)

    def test_page_section_detail_uses_read_serializer_for_get(self):
        view = PageSectionDetailView()
        view.request = APIRequestFactory().get("/api/v1/pages/sections/00000000-0000-0000-0000-000000000001/")
        self.assertIs(view.get_serializer_class(), PageSectionSerializer)
