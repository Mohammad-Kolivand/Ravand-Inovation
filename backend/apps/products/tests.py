from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from apps.audit_logs.models import AuditLog
from .models import Product


User = get_user_model()


class ProductSoftDeleteTests(TestCase):

    def setUp(self):
        self.client = APIClient()

        self.admin = User.objects.create_superuser(
            username="product-admin",
            password="test-password",
        )

        self.product = Product.objects.create(
            title="Test Product",
            status="published",
        )

        self.detail_url = reverse(
            "product-detail",
            kwargs={"slug": self.product.slug},
        )
        self.list_url = reverse("product-list-create")

        self.client.force_authenticate(user=self.admin)

    def test_delete_product_uses_soft_delete(self):
        response = self.client.delete(self.detail_url)

        self.assertEqual(response.status_code, 204)

        self.product.refresh_from_db()

        self.assertTrue(self.product.is_deleted)
        self.assertIsNotNone(self.product.deleted_at)
        self.assertTrue(
            Product.objects.filter(pk=self.product.pk).exists()
        )

    def test_delete_product_creates_audit_log(self):
        response = self.client.delete(self.detail_url)

        self.assertEqual(response.status_code, 204)
        self.assertTrue(
            AuditLog.objects.filter(
                action="DELETE_PRODUCT",
                resource_type="product",
                resource_id=str(self.product.id),
                user=self.admin,
            ).exists()
        )

    def test_deleted_product_is_hidden_from_public_api(self):
        self.product.soft_delete()
        self.client.force_authenticate(user=None)

        list_response = self.client.get(self.list_url)

        self.assertEqual(list_response.status_code, 200)
        products = list_response.data["data"]["results"]

        self.assertNotIn(
            self.product.slug,
            [item["slug"] for item in products],
        )

        detail_response = self.client.get(self.detail_url)
        self.assertEqual(detail_response.status_code, 404)

    def test_admin_can_access_and_restore_deleted_product(self):
        self.product.soft_delete()

        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, 200)

        self.product.restore()
        self.product.refresh_from_db()

        self.assertFalse(self.product.is_deleted)
        self.assertIsNone(self.product.deleted_at)
