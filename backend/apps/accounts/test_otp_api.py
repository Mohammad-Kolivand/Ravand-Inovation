import re

from django.contrib.auth import get_user_model
from django.test import override_settings

from rest_framework.test import APIClient, APITestCase

User = get_user_model()


class FakeSMSProvider:
    messages = []

    def send(self, phone_number, message):
        self.__class__.messages.append({
            "phone_number": phone_number,
            "message": message,
        })
        return True


@override_settings(
    OTP_SMS_PROVIDER="apps.accounts.test_otp_api.FakeSMSProvider",
    REST_FRAMEWORK={
        "DEFAULT_THROTTLE_RATES": {
            "otp_request": "1000/minute",
            "otp_verify": "1000/minute",
        }
    },
)
class OTPAuthenticationAPITests(APITestCase):
    phone_number = "+989121234567"

    def setUp(self):
        FakeSMSProvider.messages = []
        self.client = APIClient(enforce_csrf_checks=True)

        response = self.client.get("/api/v1/auth/csrf/")
        self.assertEqual(response.status_code, 200)

        self.csrf_token = response.data["csrf_token"]

    def post_with_csrf(self, path, data, token=None):
        return self.client.post(
            path,
            data,
            format="json",
            HTTP_X_CSRFTOKEN=token or self.csrf_token,
        )

    def request_otp(self, purpose):
        return self.post_with_csrf(
            "/api/v1/auth/otp/request/",
            {
                "phone_number": self.phone_number,
                "purpose": purpose,
            },
        )

    def get_test_code(self):
        message = FakeSMSProvider.messages[-1]["message"]
        match = re.search(r"\b\d{6}\b", message)

        self.assertIsNotNone(match)
        return match.group()

    def verify_otp(self, purpose):
        return self.post_with_csrf(
            "/api/v1/auth/otp/verify/",
            {
                "phone_number": self.phone_number,
                "purpose": purpose,
                "code": self.get_test_code(),
            },
        )

    def test_csrf_is_required_for_anonymous_otp_request(self):
        response = self.client.post(
            "/api/v1/auth/otp/request/",
            {
                "phone_number": self.phone_number,
                "purpose": "registration",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 403)

    def test_registration_creates_verified_user_and_session(self):
        request_response = self.request_otp("registration")
        self.assertEqual(request_response.status_code, 200)

        verify_response = self.verify_otp("registration")
        self.assertEqual(verify_response.status_code, 200)

        user = User.objects.get(phone_number=self.phone_number)

        self.assertIsNotNone(user.phone_verified_at)
        self.assertTrue(user.is_active)
        self.assertTrue("_auth_user_id" in self.client.session)

        profile_response = self.client.get("/api/v1/auth/profile/")
        self.assertEqual(profile_response.status_code, 200)

    def test_existing_user_can_login_with_otp(self):
        user = User.objects.create_user(
            username="existing_user",
            phone_number=self.phone_number,
            password="A-strong-test-password-2026",
        )

        request_response = self.request_otp("login")
        self.assertEqual(request_response.status_code, 200)

        verify_response = self.verify_otp("login")
        self.assertEqual(verify_response.status_code, 200)

        user.refresh_from_db()

        self.assertIsNotNone(user.phone_verified_at)
        self.assertTrue("_auth_user_id" in self.client.session)

    def test_unknown_phone_cannot_login_or_register_implicitly(self):
        self.request_otp("login")

        response = self.verify_otp("login")

        self.assertEqual(response.status_code, 400)
        self.assertFalse(
            User.objects.filter(phone_number=self.phone_number).exists()
        )

    def test_registered_phone_cannot_create_duplicate_account(self):
        User.objects.create_user(
            username="already_registered",
            phone_number=self.phone_number,
        )

        self.request_otp("registration")
        response = self.verify_otp("registration")

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            User.objects.filter(phone_number=self.phone_number).count(),
            1,
        )

    def test_authenticated_user_can_verify_phone(self):
        user = User.objects.create_user(
            username="phone_owner",
            phone_number=self.phone_number,
        )

        self.client.force_login(user)

        request_response = self.request_otp("phone_verification")
        self.assertEqual(request_response.status_code, 200)

        verify_response = self.verify_otp("phone_verification")
        self.assertEqual(verify_response.status_code, 200)

        user.refresh_from_db()
        self.assertIsNotNone(user.phone_verified_at)

    def test_logout_ends_session(self):
        self.request_otp("registration")
        login_response = self.verify_otp("registration")

        self.assertEqual(login_response.status_code, 200)

        csrf_token = login_response.data["data"]["csrf_token"]

        logout_response = self.post_with_csrf(
            "/api/v1/auth/logout/",
            {},
            token=csrf_token,
        )

        self.assertEqual(logout_response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

        profile_response = self.client.get("/api/v1/auth/profile/")
        self.assertEqual(profile_response.status_code, 403)
