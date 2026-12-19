import uuid
from datetime import timedelta

from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models
from django.utils import timezone


class RavandUserManager(UserManager):
    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields.setdefault("email_verified", True)
        return super().create_superuser(
            username=username,
            email=email,
            password=password,
            **extra_fields,
        )


class User(AbstractUser):
    objects = RavandUserManager()

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    email = models.EmailField(
        unique=True,
        db_index=True,
        null=True,
        blank=True,
    )
    email_verified = models.BooleanField(default=False)

    must_change_password = models.BooleanField(default=False)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    failed_login_attempts = models.PositiveIntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"
        ordering = ["-date_joined"]

    def __str__(self):
        return self.username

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
