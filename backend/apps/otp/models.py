import uuid
from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone


def otp_expiration_default():
    return timezone.now() + timedelta(minutes=3)


class OTPPurpose(models.TextChoices):
    LOGIN = "login", "Login"
    REGISTRATION = "registration", "Registration"
    PHONE_VERIFICATION = "phone_verification", "Phone verification"


class OTPChallenge(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    phone_number = models.CharField(max_length=16, db_index=True)

    purpose = models.CharField(
        max_length=32,
        choices=OTPPurpose.choices,
    )

    code_hash = models.CharField(max_length=128)

    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(null=True, blank=True)

    expires_at = models.DateTimeField(
        default=otp_expiration_default
    )

    consumed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    attempts = models.PositiveSmallIntegerField(default=0)

    max_attempts = models.PositiveSmallIntegerField(default=5)

    requested_ip = models.GenericIPAddressField(
        null=True,
        blank=True,
    )

    class Meta:
        verbose_name = "OTP Challenge"
        verbose_name_plural = "OTP Challenges"
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["phone_number", "purpose", "created_at"],
                name="otp_phone_purpose_created",
            ),
            models.Index(
                fields=["expires_at", "consumed_at"],
                name="otp_expiry_consumed",
            ),
        ]

    def __str__(self):
        return f"{self.phone_number} - {self.purpose}"

    @property
    def is_expired(self):
        return timezone.now() >= self.expires_at

    @property
    def is_consumed(self):
        return self.consumed_at is not None

    @property
    def can_be_used(self):
        return (
            not self.is_expired
            and not self.is_consumed
            and self.attempts < self.max_attempts
        )
