import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.text import slugify

from apps.core.models import TrackableModel
from .storage import private_resume_storage


def resume_upload_path(instance, filename):
    # Never preserve user-controlled filenames in the storage key.
    return f"resumes/{timezone.now():%Y/%m}/{uuid.uuid4().hex}.pdf"


class JobPosting(TrackableModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"
        ARCHIVED = "archived", "Archived"

    class EmploymentType(models.TextChoices):
        FULL_TIME = "full_time", "Full time"
        PART_TIME = "part_time", "Part time"
        CONTRACT = "contract", "Contract"
        INTERNSHIP = "internship", "Internship"

    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, unique=True)
    department = models.CharField(max_length=120)
    location = models.CharField(max_length=160, blank=True, default="")
    employment_type = models.CharField(
        max_length=20, choices=EmploymentType.choices, default=EmploymentType.FULL_TIME
    )
    description = models.TextField()
    responsibilities = models.TextField(blank=True, default="")
    requirements = models.TextField(blank=True, default="")
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.DRAFT, db_index=True)
    published_at = models.DateTimeField(null=True, blank=True)
    closes_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-published_at", "-created_at"]
        indexes = [
            models.Index(fields=["status", "published_at"], name="career_job_status_pub"),
            models.Index(fields=["closes_at"], name="career_job_closes"),
        ]

    def __str__(self):
        return self.title

    @property
    def is_open(self):
        return (
            self.status == self.Status.PUBLISHED
            and (self.closes_at is None or self.closes_at >= timezone.now())
        )

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:180] or uuid.uuid4().hex[:12]
            candidate = base
            suffix = 1
            qs = JobPosting.objects.all()
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            while qs.filter(slug=candidate).exists():
                candidate = f"{base}-{suffix}"
                suffix += 1
            self.slug = candidate

        if self.status == self.Status.PUBLISHED and self.published_at is None:
            self.published_at = timezone.now()

        super().save(*args, **kwargs)


class JobApplication(TrackableModel):
    class Status(models.TextChoices):
        SUBMITTED = "submitted", "Submitted"
        REVIEWING = "reviewing", "Reviewing"
        SHORTLISTED = "shortlisted", "Shortlisted"
        REJECTED = "rejected", "Rejected"
        HIRED = "hired", "Hired"

    class ScanStatus(models.TextChoices):
        PENDING = "pending", "Pending scan"
        CLEAN = "clean", "Clean"
        INFECTED = "infected", "Infected"

    job = models.ForeignKey(
        JobPosting, on_delete=models.PROTECT, related_name="applications"
    )
    applicant = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="job_applications"
    )
    full_name = models.CharField(max_length=160)
    email = models.EmailField(blank=True, default="")
    phone_number = models.CharField(max_length=16)
    cover_letter = models.TextField(blank=True, default="", max_length=5000)
    resume = models.FileField(
        storage=private_resume_storage,
        upload_to=resume_upload_path,
        max_length=255,
        validators=[],
    )
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.SUBMITTED, db_index=True
    )
    scan_status = models.CharField(
        max_length=16, choices=ScanStatus.choices, default=ScanStatus.PENDING, db_index=True
    )
    privacy_consent_at = models.DateTimeField()
    privacy_notice_version = models.CharField(max_length=32, default="v1")
    submitted_at = models.DateTimeField(default=timezone.now, db_index=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_job_applications",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    internal_note = models.TextField(blank=True, default="", max_length=5000)

    class Meta:
        ordering = ["-submitted_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["job", "applicant"], name="unique_applicant_per_job"
            )
        ]
        indexes = [
            models.Index(fields=["job", "status"], name="career_app_job_status"),
            models.Index(fields=["scan_status", "submitted_at"], name="career_app_scan_date"),
        ]

    def __str__(self):
        return f"{self.full_name} - {self.job.title}"

    def delete(self, *args, **kwargs):
        storage = self.resume.storage
        name = self.resume.name
        super().delete(*args, **kwargs)
        if name and storage.exists(name):
            storage.delete(name)
