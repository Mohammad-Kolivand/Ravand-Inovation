from django.conf import settings
from django.db import models

from apps.core.models import TrackableModel


class ContactMessage(TrackableModel):
    class Status(models.TextChoices):
        NEW = "new", "New"
        IN_PROGRESS = "in_progress", "In progress"
        RESOLVED = "resolved", "Resolved"
        SPAM = "spam", "Spam"

    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone_number = models.CharField(max_length=16, blank=True, default="")
    subject = models.CharField(max_length=180)
    message = models.TextField(max_length=5000)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
        db_index=True,
    )
    internal_note = models.TextField(blank=True, default="", max_length=3000)
    privacy_consent_at = models.DateTimeField()
    privacy_notice_version = models.CharField(max_length=32, default="v1")

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "created_at"], name="contact_status_date"),
        ]

    def __str__(self):
        return f"{self.subject} - {self.name}"
