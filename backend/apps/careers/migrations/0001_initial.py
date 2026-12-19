import uuid

import django.db.models.deletion
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models

import apps.careers.models
import apps.careers.storage


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="JobPosting",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("title", models.CharField(max_length=180)),
                ("slug", models.SlugField(max_length=200, unique=True)),
                ("department", models.CharField(max_length=120)),
                ("location", models.CharField(blank=True, default="", max_length=160)),
                ("employment_type", models.CharField(choices=[("full_time", "Full time"), ("part_time", "Part time"), ("contract", "Contract"), ("internship", "Internship")], default="full_time", max_length=20)),
                ("description", models.TextField()),
                ("responsibilities", models.TextField(blank=True, default="")),
                ("requirements", models.TextField(blank=True, default="")),
                ("status", models.CharField(choices=[("draft", "Draft"), ("published", "Published"), ("archived", "Archived")], db_index=True, default="draft", max_length=16)),
                ("published_at", models.DateTimeField(blank=True, null=True)),
                ("closes_at", models.DateTimeField(blank=True, null=True)),
                ("created_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="%(class)s_created", to=settings.AUTH_USER_MODEL)),
                ("updated_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="%(class)s_updated", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-published_at", "-created_at"]},
        ),
        migrations.CreateModel(
            name="JobApplication",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("full_name", models.CharField(max_length=160)),
                ("email", models.EmailField(blank=True, default="", max_length=254)),
                ("phone_number", models.CharField(max_length=16)),
                ("cover_letter", models.TextField(blank=True, default="", max_length=5000)),
                ("resume", models.FileField(max_length=255, storage=apps.careers.storage.PrivateResumeStorage(), upload_to=apps.careers.models.resume_upload_path)),
                ("status", models.CharField(choices=[("submitted", "Submitted"), ("reviewing", "Reviewing"), ("shortlisted", "Shortlisted"), ("rejected", "Rejected"), ("hired", "Hired")], db_index=True, default="submitted", max_length=16)),
                ("scan_status", models.CharField(choices=[("pending", "Pending scan"), ("clean", "Clean"), ("infected", "Infected")], db_index=True, default="pending", max_length=16)),
                ("privacy_consent_at", models.DateTimeField()),
                ("privacy_notice_version", models.CharField(default="v1", max_length=32)),
                ("submitted_at", models.DateTimeField(db_index=True, default=django.utils.timezone.now)),
                ("internal_note", models.TextField(blank=True, default="", max_length=5000)),
                ("applicant", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="job_applications", to=settings.AUTH_USER_MODEL)),
                ("created_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="%(class)s_created", to=settings.AUTH_USER_MODEL)),
                ("job", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="applications", to="careers.jobposting")),
                ("reviewed_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="reviewed_job_applications", to=settings.AUTH_USER_MODEL)),
                ("updated_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="%(class)s_updated", to=settings.AUTH_USER_MODEL)),
                ("reviewed_at", models.DateTimeField(blank=True, null=True)),
            ],
            options={"ordering": ["-submitted_at"]},
        ),
        migrations.AddConstraint(
            model_name="jobapplication",
            constraint=models.UniqueConstraint(fields=("job", "applicant"), name="unique_applicant_per_job"),
        ),
        migrations.AddIndex(
            model_name="jobposting",
            index=models.Index(fields=["status", "published_at"], name="career_job_status_pub"),
        ),
        migrations.AddIndex(
            model_name="jobposting",
            index=models.Index(fields=["closes_at"], name="career_job_closes"),
        ),
        migrations.AddIndex(
            model_name="jobapplication",
            index=models.Index(fields=["job", "status"], name="career_app_job_status"),
        ),
        migrations.AddIndex(
            model_name="jobapplication",
            index=models.Index(fields=["scan_status", "submitted_at"], name="career_app_scan_date"),
        ),
    ]
