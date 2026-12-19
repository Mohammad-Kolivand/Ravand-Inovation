import uuid
from datetime import timedelta

from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models
from django.utils import timezone


phone_validator = RegexValidator(
    regex=r"^\+[1-9]\d{7,14}$",
    message="Enter a valid phone number in international format.",
)


class User(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    email = models.EmailField(
        unique=True,
        db_index=True,
        null=True,
        blank=True,
    )

    phone_number = models.CharField(
        max_length=16,
        unique=True,
        null=True,
        blank=True,
        validators=[phone_validator],
        db_index=True,
    )

    phone_verified_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    must_change_password = models.BooleanField(default=False)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    failed_login_attempts = models.PositiveIntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"
        ordering = ["-date_joined"]

    def __str__(self):
        return self.phone_number or self.username

    @property
    def is_phone_verified(self):
        return self.phone_verified_at is not None

    def lock_account(self, duration_minutes=30):
        self.locked_until = timezone.now() + timedelta(
            minutes=duration_minutes
        )
        self.save(update_fields=["locked_until"])

    def is_locked(self):
        return bool(
            self.locked_until
            and self.locked_until > timezone.now()
        )

    def reset_failed_attempts(self):
        self.failed_login_attempts = 0
        self.locked_until = None
        self.save(
            update_fields=[
                "failed_login_attempts",
                "locked_until",
            ]
        )

    def increment_failed_attempts(self):
        self.failed_login_attempts += 1

        update_fields = ["failed_login_attempts"]

        if self.failed_login_attempts >= 5:
            self.locked_until = timezone.now() + timedelta(minutes=30)
            update_fields.append("locked_until")

        self.save(update_fields=update_fields)
