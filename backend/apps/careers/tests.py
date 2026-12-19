from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from unittest.mock import patch
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.roles import get_role_group_name
from apps.careers.models import JobApplication, JobPosting
from apps.careers.services import scan_resume


User = get_user_model()


def valid_pdf(name="resume.pdf"):
    return SimpleUploadedFile(
        name,
        b"%PDF-1.4\n% Ravand test resume\n%%EOF\n",
        content_type="application/pdf",
    )


@override_settings(RESUME_VIRUS_SCAN_ENABLED=False)
class CareersAPITests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("sync_roles", verbosity=0)
        cls.hr = User.objects.create_user(
            username="hr_user", email="hr@example.test", password="Strong-test-pass-123", is_staff=True
        )
        cls.hr.groups.add(Group.objects.get(name=get_role_group_name("HR Manager")))
        cls.applicant = User.objects.create_user(
            username="applicant", email="applicant@example.test", password="Strong-test-pass-123",
            phone_number="+989121234567", phone_verified_at=timezone.now(),
        )
        cls.unverified = User.objects.create_user(
            username="unverified", email="unverified@example.test", password="Strong-test-pass-123",
            phone_number="+989121234568",
        )
        cls.job = JobPosting.objects.create(
            title="Backend Developer",
            department="Engineering",
            description="Build reliable services.",
            status=JobPosting.Status.PUBLISHED,
        )
        cls.draft = JobPosting.objects.create(
            title="Private Role",
            department="Engineering",
            description="Not public.",
            status=JobPosting.Status.DRAFT,
        )

    def setUp(self):
        cache.clear()
        self.client = APIClient()

    def test_public_job_list_hides_drafts(self):
        response = self.client.get("/api/v1/careers/jobs/")
        self.assertEqual(response.status_code, 200)
        results = response.data["data"]["results"]
        self.assertEqual([item["slug"] for item in results], [self.job.slug])

    def test_public_job_detail_hides_drafts(self):
        response = self.client.get(f"/api/v1/careers/jobs/{self.draft.slug}/")
        self.assertEqual(response.status_code, 404)

    def test_anonymous_user_cannot_apply(self):
        response = self.client.post(
            f"/api/v1/careers/jobs/{self.job.slug}/apply/",
            {"full_name": "Test Applicant", "resume": valid_pdf(), "privacy_consent": True, "privacy_notice_version": "v1"},
            format="multipart",
        )
        self.assertEqual(response.status_code, 403)

    def test_unverified_phone_is_rejected_before_upload_processing(self):
        self.client.force_authenticate(self.unverified)
        response = self.client.post(
            f"/api/v1/careers/jobs/{self.job.slug}/apply/",
            {"full_name": "Test Applicant", "resume": valid_pdf(), "privacy_consent": True},
            format="multipart",
        )
        self.assertEqual(response.status_code, 403)

    def test_verified_user_can_submit_pdf_resume(self):
        self.client.force_authenticate(self.applicant)
        response = self.client.post(
            f"/api/v1/careers/jobs/{self.job.slug}/apply/",
            {
                "full_name": "Test Applicant",
                "email": "applicant@example.test",
                "resume": valid_pdf(),
                "privacy_consent": True, "privacy_notice_version": "v1",
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, 201)
        application = JobApplication.objects.get(applicant=self.applicant, job=self.job)
        self.assertEqual(application.scan_status, JobApplication.ScanStatus.PENDING)
        self.assertEqual(application.privacy_notice_version, "v1")
        self.assertTrue(application.resume.name.startswith("resumes/"))
        with self.assertRaises(ValueError):
            _ = application.resume.url

    def test_non_pdf_file_is_rejected(self):
        self.client.force_authenticate(self.applicant)
        response = self.client.post(
            f"/api/v1/careers/jobs/{self.job.slug}/apply/",
            {
                "full_name": "Test Applicant",
                "resume": SimpleUploadedFile("resume.txt", b"not a pdf"),
                "privacy_consent": True,
            "privacy_notice_version": "v1",
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(JobApplication.objects.count(), 0)

    def test_duplicate_application_is_rejected(self):
        self.client.force_authenticate(self.applicant)
        payload = {
            "full_name": "Test Applicant",
            "resume": valid_pdf(),
            "privacy_consent": True,
            "privacy_notice_version": "v1",
        }
        first = self.client.post(
            f"/api/v1/careers/jobs/{self.job.slug}/apply/", payload, format="multipart"
        )
        self.assertEqual(first.status_code, 201)
        second = self.client.post(
            f"/api/v1/careers/jobs/{self.job.slug}/apply/",
            {"full_name": "Test Applicant", "resume": valid_pdf(), "privacy_consent": True, "privacy_notice_version": "v1"},
            format="multipart",
        )
        self.assertEqual(second.status_code, 400)

    def test_only_hr_role_can_access_custom_dashboard(self):
        self.client.force_authenticate(self.applicant)
        denied = self.client.get("/api/v1/careers/admin/dashboard/")
        self.assertEqual(denied.status_code, 403)

        self.client.force_authenticate(self.hr)
        allowed = self.client.get("/api/v1/careers/admin/dashboard/")
        self.assertEqual(allowed.status_code, 200)
        self.assertIn("total_applications", allowed.data)

    def test_hr_can_create_job_posting(self):
        self.client.force_authenticate(self.hr)
        response = self.client.post(
            "/api/v1/careers/admin/jobs/",
            {
                "title": "QA Engineer",
                "department": "Quality",
                "description": "Test the platform.",
                "status": "draft",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertTrue(JobPosting.objects.filter(title="QA Engineer").exists())

    def test_resume_download_is_blocked_until_scan_is_clean(self):
        self.client.force_authenticate(self.applicant)
        response = self.client.post(
            f"/api/v1/careers/jobs/{self.job.slug}/apply/",
            {"full_name": "Test Applicant", "resume": valid_pdf(), "privacy_consent": True, "privacy_notice_version": "v1"},
            format="multipart",
        )
        self.assertEqual(response.status_code, 201)
        application = JobApplication.objects.get(applicant=self.applicant, job=self.job)

        self.client.force_authenticate(self.hr)
        blocked = self.client.get(
            f"/api/v1/careers/admin/applications/{application.pk}/resume/"
        )
        self.assertEqual(blocked.status_code, 409)

        application.scan_status = JobApplication.ScanStatus.CLEAN
        application.save(update_fields=["scan_status", "updated_at"])
        downloaded = self.client.get(
            f"/api/v1/careers/admin/applications/{application.pk}/resume/"
        )
        self.assertEqual(downloaded.status_code, 200)
        self.assertEqual(downloaded["Content-Type"], "application/pdf")
        self.assertIn("attachment", downloaded["Content-Disposition"])
        self.assertEqual(downloaded["X-Content-Type-Options"], "nosniff")


    def test_current_privacy_notice_version_is_publicly_discoverable(self):
        response = self.client.get("/api/v1/careers/privacy-notice-version/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["version"], "v1")

    def test_stale_privacy_notice_version_is_rejected(self):
        self.client.force_authenticate(self.applicant)
        response = self.client.post(
            f"/api/v1/careers/jobs/{self.job.slug}/apply/",
            {
                "full_name": "Test Applicant",
                "resume": valid_pdf(),
                "privacy_consent": True,
                "privacy_notice_version": "old-version",
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(JobApplication.objects.count(), 0)


    def test_pdf_extension_with_invalid_signature_is_rejected(self):
        self.client.force_authenticate(self.applicant)
        response = self.client.post(
            f"/api/v1/careers/jobs/{self.job.slug}/apply/",
            {
                "full_name": "Test Applicant",
                "resume": SimpleUploadedFile("resume.pdf", b"not a real PDF"),
                "privacy_consent": True,
                "privacy_notice_version": "v1",
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(JobApplication.objects.count(), 0)

    def test_applicant_can_only_see_own_applications(self):
        other = User.objects.create_user(
            username="other_applicant",
            email="other-applicant@example.test",
            password="Strong-test-pass-123",
            phone_number="+989121234569",
            phone_verified_at=timezone.now(),
        )
        JobApplication.objects.create(
            job=self.job,
            applicant=other,
            full_name="Other Applicant",
            phone_number=other.phone_number,
            privacy_consent_at=timezone.now(),
            privacy_notice_version="v1",
            resume=valid_pdf(),
        )
        self.client.force_authenticate(self.applicant)
        response = self.client.get("/api/v1/careers/my-applications/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"]["count"], 0)


    def test_application_status_transition_is_enforced(self):
        application = JobApplication.objects.create(
            job=self.job,
            applicant=self.applicant,
            full_name="Test Applicant",
            phone_number=self.applicant.phone_number,
            privacy_consent_at=timezone.now(),
            resume=valid_pdf(),
        )
        self.client.force_authenticate(self.hr)
        response = self.client.patch(
            f"/api/v1/careers/admin/applications/{application.pk}/",
            {"status": "hired"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)


class ResumeScannerTests(TestCase):
    @override_settings(
        RESUME_VIRUS_SCAN_ENABLED=True,
        CLAMAV_HOST="clamav",
        CLAMAV_PORT=3310,
        CLAMAV_TIMEOUT=5,
    )
    @patch("clamd.ClamdNetworkSocket")
    def test_clean_result_is_accepted(self, scanner_class):
        scanner_class.return_value.instream.return_value = {"stream": ("OK", None)}
        self.assertEqual(scan_resume(valid_pdf()), "clean")

    @override_settings(RESUME_VIRUS_SCAN_ENABLED=True)
    @patch("clamd.ClamdNetworkSocket")
    def test_infected_result_is_rejected(self, scanner_class):
        scanner_class.return_value.instream.return_value = {
            "stream": ("FOUND", "test-signature")
        }
        with self.assertRaises(ValidationError):
            scan_resume(valid_pdf())

    @override_settings(RESUME_VIRUS_SCAN_ENABLED=True)
    @patch("clamd.ClamdNetworkSocket")
    def test_scanner_outage_fails_closed(self, scanner_class):
        scanner_class.side_effect = OSError("scanner unavailable")
        with self.assertRaises(ValidationError):
            scan_resume(valid_pdf())

