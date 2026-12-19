from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase

from .models import AuditLog


User = get_user_model()


class AuditLogPaginationTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(
            username="audit-admin",
            email="audit-admin@example.com",
            password="TestPassword123!",
        )
        self.client.force_authenticate(user=self.admin)
        self.url = reverse("auditlog_list")

        AuditLog.objects.bulk_create([
            AuditLog(
                user=self.admin,
                action=f"TEST_ACTION_{i}",
                resource_type="test",
                resource_id=str(i),
            )
            for i in range(25)
        ])

    def test_audit_logs_use_standard_paginated_response(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["success"])
        self.assertEqual(response.data["data"]["count"], 25)
        self.assertEqual(len(response.data["data"]["results"]), 20)
        self.assertEqual(response.data["data"]["current_page"], 1)

    def test_audit_logs_support_second_page(self):
        response = self.client.get(self.url, {"page": 2})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"]["current_page"], 2)
        self.assertEqual(len(response.data["data"]["results"]), 5)

    def test_page_size_query_parameter_is_supported(self):
        response = self.client.get(self.url, {"page_size": 5})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"]["count"], 25)
        self.assertEqual(len(response.data["data"]["results"]), 5)

    def test_page_size_is_limited_to_100(self):
        response = self.client.get(self.url, {"page_size": 500})

        self.assertEqual(response.status_code, 200)
        self.assertLessEqual(len(response.data["data"]["results"]), 100)
