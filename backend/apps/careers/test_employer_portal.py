from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from rest_framework.test import APITestCase

from apps.accounts.roles import get_role_group_name
from apps.careers.models import JobApplication, JobPosting

User = get_user_model()


def resume_file():
    return SimpleUploadedFile(
        "resume.pdf",
        b"%PDF-1.4\n% Employer portal test\n%%EOF\n",
        content_type="application/pdf",
    )


class EmployerPortalTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        employer_group, _ = Group.objects.get_or_create(
            name=get_role_group_name("Employer")
        )
        cls.employer = User.objects.create_user(
            username="employer_one",
            email="employer-one@example.test",
            password="A-strong-employer-password-2026!",
        )
        cls.employer.groups.add(employer_group)
        cls.other_employer = User.objects.create_user(
            username="employer_two",
            email="employer-two@example.test",
            password="A-strong-employer-password-2026!",
        )
        cls.other_employer.groups.add(employer_group)
        cls.applicant = User.objects.create_user(
            username="candidate_one",
            email="candidate-one@example.test",
            password="A-strong-candidate-password-2026!",
        )
        cls.own_job = JobPosting.objects.create(
            title="Employer One Role",
            department="Engineering",
            description="Role owned by employer one.",
            status=JobPosting.Status.PUBLISHED,
            created_by=cls.employer,
        )
        cls.other_job = JobPosting.objects.create(
            title="Employer Two Role",
            department="Engineering",
            description="Role owned by employer two.",
            status=JobPosting.Status.PUBLISHED,
            created_by=cls.other_employer,
        )
        cls.own_application = JobApplication.objects.create(
            job=cls.own_job,
            applicant=cls.applicant,
            full_name="Candidate One",
            email=cls.applicant.email,
            phone_number="+4915112345678",
            privacy_consent_at=timezone.now(),
            resume=resume_file(),
        )
        cls.other_application = JobApplication.objects.create(
            job=cls.other_job,
            applicant=cls.applicant,
            full_name="Candidate One",
            email=cls.applicant.email,
            phone_number="+4915112345678",
            privacy_consent_at=timezone.now(),
            resume=resume_file(),
        )

    def setUp(self):
        self.client.force_authenticate(self.employer)

    def test_employer_only_sees_own_jobs(self):
        response = self.client.get("/api/v1/careers/employer/jobs/")
        self.assertEqual(response.status_code, 200)
        results = response.data["data"]["results"]
        self.assertEqual([item["slug"] for item in results], [self.own_job.slug])

    def test_employer_cannot_open_another_employers_job(self):
        response = self.client.get(
            f"/api/v1/careers/employer/jobs/{self.other_job.slug}/"
        )
        self.assertEqual(response.status_code, 404)

    def test_employer_only_sees_applications_for_own_jobs(self):
        response = self.client.get("/api/v1/careers/employer/applications/")
        self.assertEqual(response.status_code, 200)
        results = response.data["data"]["results"]
        self.assertEqual(len(results), 1)
        self.assertEqual(str(results[0]["id"]), str(self.own_application.pk))

    def test_employer_cannot_review_another_employers_application(self):
        response = self.client.patch(
            f"/api/v1/careers/employer/applications/{self.other_application.pk}/",
            {"status": "reviewing"},
            format="json",
        )
        self.assertEqual(response.status_code, 404)

    def test_employer_can_update_status_of_own_application(self):
        response = self.client.patch(
            f"/api/v1/careers/employer/applications/{self.own_application.pk}/",
            {"status": "reviewing"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.own_application.refresh_from_db()
        self.assertEqual(self.own_application.status, JobApplication.Status.REVIEWING)

    def test_employer_can_download_clean_resume_for_own_job(self):
        self.own_application.scan_status = JobApplication.ScanStatus.CLEAN
        self.own_application.save(update_fields=["scan_status", "updated_at"])
        response = self.client.get(
            f"/api/v1/careers/employer/applications/{self.own_application.pk}/resume/"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertIn("private, no-store", response["Cache-Control"])

    def test_employer_cannot_download_resume_for_another_employers_job(self):
        self.other_application.scan_status = JobApplication.ScanStatus.CLEAN
        self.other_application.save(update_fields=["scan_status", "updated_at"])
        response = self.client.get(
            f"/api/v1/careers/employer/applications/{self.other_application.pk}/resume/"
        )
        self.assertEqual(response.status_code, 404)

    def test_applicant_can_retrieve_own_application_detail(self):
        self.client.force_authenticate(self.applicant)
        response = self.client.get(
            f"/api/v1/careers/my-applications/{self.own_application.pk}/"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(str(response.data["id"]), str(self.own_application.pk))
