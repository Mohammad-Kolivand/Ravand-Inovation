from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.roles import get_role_group_name

User = get_user_model()


class RecruitmentRoleBoundaryTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.legacy_employer = User.objects.create_user(
            username="legacy_employer", email="legacy-employer@example.test",
            password="A-strong-employer-password-2026!",
        )
        old_group, _ = Group.objects.get_or_create(name="Ravand | Employer")
        cls.legacy_employer.groups.add(old_group)
        cls.hr = User.objects.create_user(
            username="hr_recruiter", email="hr-recruiter@example.test",
            password="A-strong-hr-password-2026!",
        )
        hr_group, _ = Group.objects.get_or_create(name=get_role_group_name("HR Manager"))
        cls.hr.groups.add(hr_group)

    def setUp(self):
        self.client = APIClient()

    def test_legacy_employer_portal_routes_are_not_exposed(self):
        self.client.force_authenticate(self.legacy_employer)
        paths = [
            "/api/v1/careers/employer/dashboard/",
            "/api/v1/careers/employer/jobs/",
            "/api/v1/careers/employer/applications/",
        ]
        for path in paths:
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 404)

    def test_hr_can_access_recruitment_management_endpoints(self):
        self.client.force_authenticate(self.hr)
        self.assertEqual(self.client.get("/api/v1/careers/admin/jobs/").status_code, 200)
        self.assertEqual(self.client.get("/api/v1/careers/admin/applications/").status_code, 200)
