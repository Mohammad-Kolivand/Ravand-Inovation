from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.roles import get_role_group_name


User = get_user_model()


class DashboardSummaryAPITests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_user(
            username="dashboard_admin",
            email="dashboard-admin@example.test",
            password="A-strong-admin-password-2026",
        )
        group, _ = Group.objects.get_or_create(
            name=get_role_group_name("Administrator")
        )
        cls.admin.groups.add(group)

    def test_dashboard_requires_administrator_role(self):
        client = APIClient()
        response = client.get("/api/v1/dashboard/")
        self.assertEqual(response.status_code, 401)

    def test_administrator_can_read_dashboard_summary(self):
        client = APIClient()
        client.force_authenticate(self.admin)
        response = client.get("/api/v1/dashboard/")

        self.assertEqual(response.status_code, 200)
        self.assertIn("counts", response.data["data"])
        self.assertIn("recent_activity", response.data["data"])
        self.assertIn("new_contact_messages", response.data["data"]["counts"])
