import hashlib
import hmac
import secrets
from datetime import timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import connection, transaction
from django.utils import timezone

from apps.otp.models import OTPChallenge, OTPPurpose
from apps.otp.services.providers import get_sms_provider


class OTPService:
    CODE_LENGTH = 6
    EXPIRY_MINUTES = 3
    MAX_ATTEMPTS = 5
    RESEND_COOLDOWN_SECONDS = 60
    MAX_REQUESTS_PER_HOUR = 5

    @staticmethod
    def _hash_code(phone_number, purpose, code):
        secret = settings.SECRET_KEY.encode("utf-8")
        value = f"{phone_number}:{purpose}:{code}".encode("utf-8")

        return hmac.new(
            secret,
            value,
            hashlib.sha256,
        ).hexdigest()

    @classmethod
    def _generate_code(cls):
        return f"{secrets.randbelow(10 ** cls.CODE_LENGTH):0{cls.CODE_LENGTH}d}"

    @staticmethod
    def _lock_phone_purpose(phone_number, purpose):
        if connection.vendor != "postgresql":
            return

        lock_name = f"ravand-otp:{phone_number}:{purpose}"

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                [lock_name],
            )

    @classmethod
    def request_code(cls, phone_number, purpose, request=None):
        if purpose not in OTPPurpose.values:
            raise ValidationError("Invalid OTP purpose.")

        requested_ip = None

        if request:
            requested_ip = request.META.get("REMOTE_ADDR")

        code = cls._generate_code()
        code_hash = cls._hash_code(phone_number, purpose, code)

        with transaction.atomic():
            cls._lock_phone_purpose(phone_number, purpose)

            now = timezone.now()

            recent_requests = OTPChallenge.objects.filter(
                phone_number=phone_number,
                purpose=purpose,
                created_at__gte=now - timedelta(hours=1),
            )

            if recent_requests.count() >= cls.MAX_REQUESTS_PER_HOUR:
                raise ValidationError(
                    "Too many OTP requests. Try again later."
                )

            last_request = recent_requests.order_by(
                "-created_at"
            ).first()

            if last_request:
                elapsed = (now - last_request.created_at).total_seconds()

                if elapsed < cls.RESEND_COOLDOWN_SECONDS:
                    raise ValidationError(
                        "Please wait before requesting another code."
                    )

            challenge = OTPChallenge.objects.create(
                phone_number=phone_number,
                purpose=purpose,
                code_hash=code_hash,
                expires_at=now + timedelta(minutes=cls.EXPIRY_MINUTES),
                max_attempts=cls.MAX_ATTEMPTS,
                requested_ip=requested_ip,
            )

        message = f"Your Ravand verification code is: {code}"

        try:
            provider = get_sms_provider()
            sent = provider.send(phone_number, message)

            if not sent:
                raise RuntimeError(
                    "SMS provider failed to send the message."
                )

        except Exception:
            challenge.delete()
            raise

        with transaction.atomic():
            cls._lock_phone_purpose(phone_number, purpose)

            now = timezone.now()

            challenge = OTPChallenge.objects.select_for_update().get(
                pk=challenge.pk
            )

            OTPChallenge.objects.filter(
                phone_number=phone_number,
                purpose=purpose,
                consumed_at__isnull=True,
                sent_at__isnull=False,
            ).exclude(
                pk=challenge.pk
            ).update(
                consumed_at=now
            )

            challenge.sent_at = now
            challenge.expires_at = now + timedelta(
                minutes=cls.EXPIRY_MINUTES
            )
            challenge.save(
                update_fields=["sent_at", "expires_at"]
            )

        return challenge

    @classmethod
    def verify_code(cls, phone_number, purpose, code):
        with transaction.atomic():
            cls._lock_phone_purpose(phone_number, purpose)

            challenge = (
                OTPChallenge.objects.select_for_update()
                .filter(
                    phone_number=phone_number,
                    purpose=purpose,
                    consumed_at__isnull=True,
                    sent_at__isnull=False,
                )
                .order_by("-created_at")
                .first()
            )

            if challenge is None or not challenge.can_be_used:
                return False

            expected_hash = cls._hash_code(
                phone_number,
                purpose,
                code,
            )

            challenge.attempts += 1

            valid = hmac.compare_digest(
                challenge.code_hash,
                expected_hash,
            )

            if valid:
                challenge.consumed_at = timezone.now()
                challenge.save(
                    update_fields=["attempts", "consumed_at"]
                )
                return True

            challenge.save(update_fields=["attempts"])
            return False
