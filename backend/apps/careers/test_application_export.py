import csv
from io import StringIO

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from rest_framework.test import APITestCase

from apps.accounts.roles import get_role_group_name
from apps.audit_logs.models import AuditLog
from apps.careers.models import JobApplication, JobPosting

User = get_user_model()


class ApplicationExportTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.hr = User.objects.create_user(
            username="export_hr",
            email="export-hr@example.test",
            password="A-strong-export-password-2026!",
        )
        group, _ = Group.objects.get_or_create(
            name=get_role_group_name("HR Manager")
        )
        cls.hr.groups.add(group)
        cls.applicant = User.objects.create_user(
            username="export_candidate",
            email="export-candidate@example.test",
            password="A-strong-candidate-password-2026!",
        )
        cls.job = JobPosting.objects.create(
            title="CSV Export Role",
            department="Engineering",
            description="Export test role.",
            status=JobPosting.Status.PUBLISHED,
        )
        cls.application = JobApplication.objects.create(
            job=cls.job,
            applicant=cls.applicant,
            full_name="=1+1",
            email=cls.applicant.email,
            phone_number="+4915112345678",
            privacy_consent_at=timezone.now(),
            resume=SimpleUploadedFile(
                "resume.pdf",
                b"%PDF-1.4\n%%EOF\n",
                content_type="application/pdf",
            ),
        )

    def test_hr_can_export_applications_as_private_csv(self):
        self.client.force_authenticate(self.hr)
        response = self.client.get("/api/v1/careers/admin/applications/export/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/csv", response["Content-Type"])
        self.assertIn("private, no-store", response["Cache-Control"])
        self.assertIn("'=1+1", response.content.decode("utf-8"))
        self.assertTrue(
            AuditLog.objects.filter(action="EXPORT_JOB_APPLICATIONS").exists()
        )

    def test_regular_user_cannot_export_applications(self):
        self.client.force_authenticate(self.applicant)
        response = self.client.get("/api/v1/careers/admin/applications/export/")
        self.assertEqual(response.status_code, 403)
