from django.test import TestCase
from rest_framework.test import APIClient

from .models import Tag


class TagAPITests(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.tag = Tag.objects.create(name="Industrial Equipment")

    def test_tag_list_is_public(self):
        response = self.client.get("/api/v1/tags/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(self.tag.id, [
            item["id"] for item in response.data["data"]["results"]
        ])

    def test_tag_detail_is_public(self):
        response = self.client.get(
            f"/api/v1/tags/{self.tag.id}/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["id"], self.tag.id)
        self.assertEqual(response.data["name"], self.tag.name)

    def test_nonexistent_tag_returns_404(self):
        response = self.client.get("/api/v1/tags/999999/")

        self.assertEqual(response.status_code, 404)
