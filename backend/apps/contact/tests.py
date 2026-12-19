from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.cache import cache
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.roles import get_role_group_name
from .models import ContactMessage

User = get_user_model()


class ContactAndConsultationAPITests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.hr = User.objects.create_user(username="hr", email="hr@example.test", password="Strong-test-pass-123")
        cls.director = User.objects.create_user(username="director", email="director@example.test", password="Strong-test-pass-123")
        cls.content_admin = User.objects.create_user(username="content", email="content@example.test", password="Strong-test-pass-123")
        for user, role in [(cls.hr, "HR Manager"), (cls.director, "Director"), (cls.content_admin, "Content Admin")]:
            group, _ = Group.objects.get_or_create(name=get_role_group_name(role))
            user.groups.add(group)

    def setUp(self):
        cache.clear()
        self.client = APIClient()

    def payload(self):
        return {"name": "Test User", "email": "test@example.test", "subject": "Website inquiry", "message": "Please contact me about your services.", "privacy_consent": True, "privacy_notice_version": "v1"}

    def test_public_contact_form_creates_general_message(self):
        response = self.client.post("/api/v1/contact/messages/", self.payload(), format="json")
        self.assertEqual(response.status_code, 201)
        message = ContactMessage.objects.get()
        self.assertEqual(message.request_type, ContactMessage.RequestType.GENERAL)
        self.assertEqual(message.status, ContactMessage.Status.NEW)
        self.assertIsNotNone(message.privacy_consent_at)

    def test_contact_form_requires_privacy_consent(self):
        payload = self.payload()
        payload["privacy_consent"] = False
        response = self.client.post("/api/v1/contact/messages/", payload, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_public_consultation_is_attached_to_one_activity_domain(self):
        payload = self.payload()
        payload["activity_domain"] = "technical-services"
        response = self.client.post("/api/v1/contact/consultations/", payload, format="json")
        self.assertEqual(response.status_code, 201)
        request = ContactMessage.objects.get()
        self.assertEqual(request.request_type, ContactMessage.RequestType.CONSULTATION)
        self.assertEqual(request.activity_domain, "technical-services")

    def test_hr_can_review_consultations_but_not_general_messages(self):
        consultation = ContactMessage.objects.create(name="Consultation User", email="consult@example.test", subject="Technical services consultation", message="We need technical support.", request_type=ContactMessage.RequestType.CONSULTATION, activity_domain="technical-services", privacy_consent_at=timezone.now())
        self.client.force_authenticate(self.hr)
        listing = self.client.get("/api/v1/contact/hr/consultations/")
        self.assertEqual(listing.status_code, 200)
        update = self.client.patch(f"/api/v1/contact/hr/consultations/{consultation.pk}/", {"status": "in_progress", "internal_note": "Follow up requested."}, format="json")
        self.assertEqual(update.status_code, 200)
        consultation.refresh_from_db()
        self.assertEqual(consultation.status, ContactMessage.Status.IN_PROGRESS)
        denied = self.client.get("/api/v1/contact/admin/messages/")
        self.assertEqual(denied.status_code, 403)

    def test_content_admin_cannot_access_hr_consultations(self):
        self.client.force_authenticate(self.content_admin)
        response = self.client.get("/api/v1/contact/hr/consultations/")
        self.assertEqual(response.status_code, 403)

    def test_only_director_can_review_general_contact_messages(self):
        ContactMessage.objects.create(name="General User", email="general@example.test", subject="General inquiry", message="A general message.", privacy_consent_at=timezone.now())
        self.client.force_authenticate(self.hr)
        self.assertEqual(self.client.get("/api/v1/contact/admin/messages/").status_code, 403)
        self.client.force_authenticate(self.director)
        self.assertEqual(self.client.get("/api/v1/contact/admin/messages/").status_code, 200)
