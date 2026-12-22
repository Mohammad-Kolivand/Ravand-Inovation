from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.urls import reverse
from rest_framework.test import APITestCase

from apps.accounts.roles import get_role_group_name
from apps.equipment.models import EquipmentCategory


User = get_user_model()


class EquipmentCategoryVisibilityTests(APITestCase):
    def setUp(self):
        self.active_category = EquipmentCategory.objects.create(
            title="Active Category",
            slug="active-category",
            is_active=True,
        )

        self.inactive_category = EquipmentCategory.objects.create(
            title="Inactive Category",
            slug="inactive-category",
            is_active=False,
        )

        self.list_url = reverse("equipment_category_list")
        self.inactive_detail_url = reverse(
            "equipment_category_detail",
            kwargs={"slug": self.inactive_category.slug},
        )

    def test_public_list_only_returns_active_categories(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 200)

        category_ids = {
            item["id"] for item in response.data["data"]["results"]
        }

        self.assertIn(str(self.active_category.id), category_ids)
        self.assertNotIn(str(self.inactive_category.id), category_ids)


    def test_equipment_count_is_returned(self):
        from apps.equipment.models import Equipment

        Equipment.objects.create(
            title="Test Equipment",
            slug="test-equipment",
            category=self.active_category,
            status="published",
        )

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 200)

        categories = response.data["data"]["results"]
        active_item = next(
            item for item in categories
            if item["id"] == str(self.active_category.id)
        )

        self.assertEqual(active_item["equipment_count"], 1)

    def test_public_cannot_retrieve_inactive_category(self):
        response = self.client.get(self.inactive_detail_url)

        self.assertEqual(response.status_code, 404)

    def test_staff_user_can_see_inactive_categories(self):
        staff_user = User.objects.create_user(
            username="equipment_staff",
            password="test-password",
            is_staff=True,
        )

        self.client.force_authenticate(user=staff_user)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 200)

        category_ids = {
            item["id"] for item in response.data["data"]["results"]
        }

        self.assertIn(str(self.inactive_category.id), category_ids)

        detail_response = self.client.get(self.inactive_detail_url)
        self.assertEqual(detail_response.status_code, 200)

    def test_content_admin_can_see_inactive_categories(self):
        manager = User.objects.create_user(
            username="equipment_content_admin",
            password="test-password",
        )

        group_name = get_role_group_name("Content Admin")
        group, _ = Group.objects.get_or_create(name=group_name)
        manager.groups.add(group)

        self.client.force_authenticate(user=manager)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 200)

        category_ids = {
            item["id"] for item in response.data["data"]["results"]
        }

        self.assertIn(str(self.inactive_category.id), category_ids)

        detail_response = self.client.get(self.inactive_detail_url)
        self.assertEqual(detail_response.status_code, 200)
