from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.roles import get_role_group_name
from .models import Article


User = get_user_model()


class ArticleAPITests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.editor = User.objects.create_user(
            username="article-editor", email="editor@example.test",
            password="Strong-test-pass-123",
        )
        cls.hr = User.objects.create_user(
            username="article-hr", email="hr@example.test",
            password="Strong-test-pass-123",
        )
        for user, role in [(cls.editor, "Content Admin"), (cls.hr, "HR Manager")]:
            group, _ = Group.objects.get_or_create(name=get_role_group_name(role))
            user.groups.add(group)

    def setUp(self):
        self.client = APIClient()

    def test_content_admin_can_publish_article(self):
        self.client.force_authenticate(self.editor)
        response = self.client.post(
            "/api/v1/articles/",
            {
                "title": "Technology Strategy",
                "slug": "technology-strategy",
                "excerpt": "A short introduction.",
                "content": "Article body.",
                "status": "published",
                "meta_title": "Technology Strategy",
                "meta_description": "Technology strategy insights.",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertTrue(Article.objects.filter(slug="technology-strategy").exists())

    def test_public_read_is_limited_to_published_articles(self):
        Article.objects.create(
            title="Published Article", slug="published-article",
            excerpt="Public excerpt", content="Public content",
            status=Article.Status.PUBLISHED,
        )
        Article.objects.create(
            title="Draft Article", slug="draft-article",
            excerpt="Private excerpt", content="Private content",
            status=Article.Status.DRAFT,
        )
        response = self.client.get("/api/v1/articles/")
        self.assertEqual(response.status_code, 200)
        body = response.data.get("data", response.data)
        results = body.get("results", [])
        self.assertEqual([item["slug"] for item in results], ["published-article"])

    def test_hr_cannot_manage_articles(self):
        self.client.force_authenticate(self.hr)
        response = self.client.post(
            "/api/v1/articles/",
            {"title": "HR article", "slug": "hr-article", "excerpt": "x", "content": "x"},
            format="json",
        )
        self.assertEqual(response.status_code, 403)
