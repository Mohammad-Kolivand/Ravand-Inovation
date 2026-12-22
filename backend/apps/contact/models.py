from django.db import models
from apps.core.models import TrackableModel


class ContactMessage(TrackableModel):
    class Status(models.TextChoices):
        NEW = "new", "New"
        IN_PROGRESS = "in_progress", "In progress"
        RESOLVED = "resolved", "Resolved"
        SPAM = "spam", "Spam"

    class RequestType(models.TextChoices):
        GENERAL = "general", "General contact"
        CONSULTATION = "consultation", "Consultation"

    class ActivityDomain(models.TextChoices):
        EQUIPMENT = "technology-equipment-infrastructure", "Technology Equipment & Infrastructure"
        LICENSES = "licenses-software-solutions", "Licenses & Software Solutions"
        TECHNICAL = "technical-services", "Technical Services"
        CONSULTING = "technology-consulting-solutions", "Technology Consulting & Solutions"
        PERMITS = "permits-regulatory-services", "Permits & Regulatory Services"
        DEVELOPMENT = "custom-software-development", "Custom Software Development"

    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone_number = models.CharField(max_length=16, blank=True, default="")
    subject = models.CharField(max_length=180)
    message = models.TextField(max_length=5000)
    request_type = models.CharField(max_length=20, choices=RequestType.choices, default=RequestType.GENERAL, db_index=True)
    activity_domain = models.CharField(max_length=80, choices=ActivityDomain.choices, blank=True, default="", db_index=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW, db_index=True)
    internal_note = models.TextField(blank=True, default="", max_length=3000)
    privacy_consent_at = models.DateTimeField()
    privacy_notice_version = models.CharField(max_length=32, default="v1")

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "created_at"], name="contact_status_date"),
            models.Index(fields=["request_type", "created_at"], name="contact_type_date"),
        ]

    def __str__(self):
        return f"{self.subject} - {self.name}"
