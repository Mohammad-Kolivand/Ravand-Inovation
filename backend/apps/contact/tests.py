from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.cache import cache
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.roles import get_role_group_name
from .models import ContactMessage


User = get_user_model()


class ContactAPITests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User.objects.create_user(
            username="support",
            email="support@example.test",
            password="Strong-test-pass-123",
        )
        cls.support = User.objects.get(username="support")
        group, _ = Group.objects.get_or_create(
            name=get_role_group_name("Support Manager")
        )
        cls.support.groups.add(group)

    def setUp(self):
        cache.clear()
        self.client = APIClient()

    def test_public_contact_form_creates_message(self):
        response = self.client.post(
            "/api/v1/contact/messages/",
            {
                "name": "Test User",
                "email": "test@example.test",
                "subject": "Website inquiry",
                "message": "Please contact me about your services.",
                "privacy_consent": True,
                "privacy_notice_version": "v1",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(ContactMessage.objects.count(), 1)
        message = ContactMessage.objects.get()
        self.assertEqual(message.status, ContactMessage.Status.NEW)
        self.assertIsNotNone(message.privacy_consent_at)

    def test_contact_form_requires_privacy_consent(self):
        response = self.client.post(
            "/api/v1/contact/messages/",
            {
                "name": "Test User",
                "email": "test@example.test",
                "subject": "Website inquiry",
                "message": "Please contact me.",
                "privacy_consent": False,
                "privacy_notice_version": "v1",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_admin_contact_messages_are_private(self):
        denied = self.client.get("/api/v1/contact/admin/messages/")
        self.assertEqual(denied.status_code, 403)

        self.client.force_authenticate(self.support)
        allowed = self.client.get("/api/v1/contact/admin/messages/")
        self.assertEqual(allowed.status_code, 200)

    def test_support_manager_can_update_message_status(self):
        message = ContactMessage.objects.create(
            name="Test User",
            email="test@example.test",
            subject="Website inquiry",
            message="Please contact me.",
            privacy_consent_at=timezone.now(),
        )
        self.client.force_authenticate(self.support)
        response = self.client.patch(
            f"/api/v1/contact/admin/messages/{message.pk}/",
            {"status": "resolved", "internal_note": "Handled."},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        message.refresh_from_db()
        self.assertEqual(message.status, ContactMessage.Status.RESOLVED)
