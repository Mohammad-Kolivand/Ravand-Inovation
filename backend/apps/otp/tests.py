import re
from datetime import timedelta

from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase, TestCase, override_settings
from django.utils import timezone

from apps.otp.models import OTPChallenge, OTPPurpose
from apps.otp.services.otp_service import OTPService
from apps.otp.services.providers import DisabledSMSProvider, get_sms_provider


class FakeSMSProvider:
    messages = []
    should_fail = False

    def send(self, phone_number, message):
        if self.__class__.should_fail:
            return False

        self.__class__.messages.append({
            "phone_number": phone_number,
            "message": message,
        })
        return True


@override_settings(
    OTP_SMS_PROVIDER="apps.otp.tests.FakeSMSProvider"
)
class OTPServiceTests(TestCase):
    phone_number = "+989121234567"

    def setUp(self):
        FakeSMSProvider.messages = []
        FakeSMSProvider.should_fail = False

    def request_code(self):
        return OTPService.request_code(
            phone_number=self.phone_number,
            purpose=OTPPurpose.LOGIN,
        )

    def get_code_from_test_provider(self):
        message = FakeSMSProvider.messages[-1]["message"]
        match = re.search(r"\b\d{6}\b", message)
        self.assertIsNotNone(match)
        return match.group()

    def test_request_creates_hashed_challenge(self):
        challenge = self.request_code()

        self.assertEqual(OTPChallenge.objects.count(), 1)
        self.assertEqual(challenge.phone_number, self.phone_number)
        self.assertEqual(challenge.purpose, OTPPurpose.LOGIN)
        self.assertNotEqual(
            challenge.code_hash,
            self.get_code_from_test_provider(),
        )
        self.assertEqual(len(challenge.code_hash), 64)

    def test_successful_request_records_sent_at(self):
        challenge = self.request_code()

        self.assertIsNotNone(challenge.sent_at)
        self.assertLessEqual(challenge.sent_at, timezone.now())

    def test_unsent_challenge_cannot_be_verified(self):
        code = "123456"
        challenge = OTPChallenge.objects.create(
            phone_number=self.phone_number,
            purpose=OTPPurpose.LOGIN,
            code_hash=OTPService._hash_code(
                self.phone_number,
                OTPPurpose.LOGIN,
                code,
            ),
            expires_at=timezone.now() + timedelta(minutes=3),
            max_attempts=OTPService.MAX_ATTEMPTS,
        )

        result = OTPService.verify_code(
            self.phone_number,
            OTPPurpose.LOGIN,
            code,
        )

        self.assertFalse(result)

        challenge.refresh_from_db()
        self.assertEqual(challenge.attempts, 0)

    def test_failed_resend_keeps_previous_code_usable(self):
        first_challenge = self.request_code()
        first_code = self.get_code_from_test_provider()

        OTPChallenge.objects.filter(pk=first_challenge.pk).update(
            created_at=timezone.now() - timedelta(seconds=61)
        )

        FakeSMSProvider.should_fail = True

        with self.assertRaises(RuntimeError):
            self.request_code()

        first_challenge.refresh_from_db()

        self.assertIsNone(first_challenge.consumed_at)
        self.assertEqual(OTPChallenge.objects.count(), 1)

        FakeSMSProvider.should_fail = False

        result = OTPService.verify_code(
            self.phone_number,
            OTPPurpose.LOGIN,
            first_code,
        )

        self.assertTrue(result)

    def test_valid_code_is_accepted_only_once(self):
        self.request_code()
        code = self.get_code_from_test_provider()

        result = OTPService.verify_code(
            self.phone_number,
            OTPPurpose.LOGIN,
            code,
        )

        self.assertTrue(result)

        result_again = OTPService.verify_code(
            self.phone_number,
            OTPPurpose.LOGIN,
            code,
        )

        self.assertFalse(result_again)

    def test_invalid_code_is_rejected(self):
        self.request_code()

        result = OTPService.verify_code(
            self.phone_number,
            OTPPurpose.LOGIN,
            "000000",
        )

        self.assertFalse(result)

        challenge = OTPChallenge.objects.get(
            phone_number=self.phone_number
        )
        self.assertEqual(challenge.attempts, 1)

    def test_expired_code_is_rejected(self):
        challenge = self.request_code()

        OTPChallenge.objects.filter(pk=challenge.pk).update(
            expires_at=timezone.now() - timedelta(minutes=1)
        )

        result = OTPService.verify_code(
            self.phone_number,
            OTPPurpose.LOGIN,
            self.get_code_from_test_provider(),
        )

        self.assertFalse(result)

    def test_maximum_attempts_are_enforced(self):
        challenge = self.request_code()

        OTPChallenge.objects.filter(pk=challenge.pk).update(
            attempts=OTPService.MAX_ATTEMPTS
        )

        result = OTPService.verify_code(
            self.phone_number,
            OTPPurpose.LOGIN,
            self.get_code_from_test_provider(),
        )

        self.assertFalse(result)

    def test_previous_challenge_is_consumed_when_new_code_is_requested(self):
        first_challenge = self.request_code()

        OTPChallenge.objects.filter(pk=first_challenge.pk).update(
            created_at=timezone.now() - timedelta(seconds=61)
        )

        second_challenge = self.request_code()

        first_challenge.refresh_from_db()

        self.assertIsNotNone(first_challenge.consumed_at)
        self.assertIsNone(second_challenge.consumed_at)

    def test_resend_cooldown_is_enforced(self):
        self.request_code()

        with self.assertRaises(Exception):
            self.request_code()

        self.assertEqual(OTPChallenge.objects.count(), 1)

    def test_hourly_request_limit_is_enforced(self):
        for index in range(OTPService.MAX_REQUESTS_PER_HOUR):
            challenge = self.request_code()

            OTPChallenge.objects.filter(pk=challenge.pk).update(
                created_at=timezone.now() - timedelta(
                    seconds=61 * (index + 1)
                )
            )

        with self.assertRaises(Exception):
            self.request_code()

        self.assertEqual(
            OTPChallenge.objects.count(),
            OTPService.MAX_REQUESTS_PER_HOUR,
        )



class SMSProviderConfigurationTests(SimpleTestCase):
    @override_settings(OTP_SMS_PROVIDER="")
    def test_empty_provider_configuration_disables_sms(self):
        provider = get_sms_provider()

        self.assertIsInstance(provider, DisabledSMSProvider)

        with self.assertRaisesMessage(
            ImproperlyConfigured,
            "SMS delivery is not configured",
        ):
            provider.send("+989121234567", "test")

    @override_settings(
        OTP_SMS_PROVIDER="apps.otp.services.providers.ConsoleSMSProvider"
    )
    def test_explicit_provider_configuration_is_loaded(self):
        provider = get_sms_provider()

        self.assertEqual(
            provider.__class__.__name__,
            "ConsoleSMSProvider",
        )


class OTPNoProviderServiceTests(TestCase):
    @override_settings(OTP_SMS_PROVIDER="")
    def test_request_does_not_keep_challenge_when_sms_is_disabled(self):
        with self.assertRaises(ImproperlyConfigured):
            OTPService.request_code(
                phone_number="+989121234567",
                purpose=OTPPurpose.LOGIN,
            )

        self.assertEqual(OTPChallenge.objects.count(), 0)
