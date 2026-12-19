from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core import mail
from django.contrib.auth.tokens import default_token_generator
from django.test import override_settings
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework.test import APITestCase

User = get_user_model()


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class EmailVerificationTests(APITestCase):
    def setUp(self):
        cache.clear()
        if hasattr(mail, "outbox"):
            mail.outbox.clear()
        self.user = User.objects.create_user(
            username="email_user",
            email="email-user@example.test",
            password="A-strong-email-password-2026!",
        )

    def test_superuser_created_by_management_manager_is_email_verified(self):
        admin = User.objects.create_superuser(
            username="initial_admin",
            email="initial-admin@example.test",
            password="A-strong-admin-password-2026!",
        )
        self.assertTrue(admin.email_verified)

    def test_verified_user_can_log_in_with_email(self):
        self.user.email_verified = True
        self.user.save(update_fields=["email_verified"])
        response = self.client.post(
            "/api/v1/auth/login/",
            {"username": self.user.email, "password": "A-strong-email-password-2026!"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["success"])

    def test_unverified_user_cannot_log_in(self):
        response = self.client.post(
            "/api/v1/auth/login/",
            {"username": "email_user", "password": "A-strong-email-password-2026!"},
            format="json",
        )
        self.assertEqual(response.status_code, 403)
        self.assertIn("Verify your email", response.data["message"])

    def test_valid_verification_token_verifies_email(self):
        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        token = default_token_generator.make_token(self.user)
        response = self.client.post(
            "/api/v1/auth/email/verify/",
            {"uid": uid, "token": token},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.email_verified)

    def test_invalid_verification_token_is_rejected(self):
        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        response = self.client.post(
            "/api/v1/auth/email/verify/",
            {"uid": uid, "token": "invalid-token"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.user.refresh_from_db()
        self.assertFalse(self.user.email_verified)

    def test_resend_sends_verification_email_for_unverified_account(self):
        response = self.client.post(
            "/api/v1/auth/email/resend-verification/",
            {"email": self.user.email},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("verify-email", mail.outbox[0].body)

    def test_resend_endpoint_does_not_disclose_unknown_email(self):
        response = self.client.post(
            "/api/v1/auth/email/resend-verification/",
            {"email": "not-found@example.test"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("If the account needs verification", response.data["message"])
