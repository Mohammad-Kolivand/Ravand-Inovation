from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from django.core.cache import cache

User = get_user_model()


class ProfileSecurityTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="editor",
            email="editor@example.com",
            password="A-strong-test-password-2026",
        )
        self.client.force_authenticate(user=self.user)

    def test_profile_cannot_grant_staff_or_superuser_access(self):
        response = self.client.patch(
            "/api/v1/auth/profile/",
            {
                "first_name": "Content",
                "is_staff": True,
                "is_superuser": True,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_staff)
        self.assertFalse(self.user.is_superuser)
        self.assertEqual(self.user.first_name, "Content")


from django.contrib.auth.models import Group
from apps.accounts.roles import get_role_group_name


class AdminUserManagementAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_user(
            username="ravand_admin",
            email="admin@example.test",
            password="A-strong-admin-password-2026",
            is_superuser=True,
        )

    def setUp(self):
        self.client.force_authenticate(self.admin)

    def test_administrator_can_create_user_with_roles(self):
        response = self.client.post(
            "/api/v1/auth/users/",
            {
                "username": "content_editor",
                "email": "editor@example.test",
                "password": "A-different-strong-password-2026!",
                "password_confirm": "A-different-strong-password-2026!",
                "roles": ["Content Admin"],
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        user = User.objects.get(username="content_editor")
        self.assertTrue(user.groups.filter(name=get_role_group_name("Content Admin")).exists())
        self.assertTrue(user.must_change_password)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_staff_user_cannot_receive_multiple_roles(self):
        response = self.client.post(
            "/api/v1/auth/users/",
            {
                "username": "multi_role_user",
                "email": "multi-role@example.test",
                "password": "A-different-strong-password-2026!",
                "password_confirm": "A-different-strong-password-2026!",
                "roles": ["Content Admin", "HR Manager"],
            },
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(User.objects.filter(username="multi_role_user").exists())

    def test_director_role_cannot_be_assigned_to_another_account(self):
        response = self.client.post(
            "/api/v1/auth/users/",
            {
                "username": "second_director",
                "email": "second-director@example.test",
                "password": "A-different-strong-password-2026!",
                "password_confirm": "A-different-strong-password-2026!",
                "roles": ["Director"],
            },
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(User.objects.filter(username="second_director").exists())

    def test_existing_account_cannot_be_promoted_to_director(self):
        user = User.objects.create_user(
            username="future_director",
            email="future-director@example.test",
            password="A-strong-user-password-2026",
        )
        response = self.client.patch(
            f"/api/v1/auth/users/{user.pk}/",
            {"roles": ["Director"]},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        user.refresh_from_db()
        self.assertFalse(user.groups.filter(name=get_role_group_name("Director")).exists())

    def test_director_account_cannot_be_updated_or_deactivated_from_user_manager(self):
        update = self.client.patch(
            f"/api/v1/auth/users/{self.admin.pk}/",
            {"is_active": False, "roles": []},
            format="json",
        )
        self.assertEqual(update.status_code, 404)
        delete = self.client.delete(f"/api/v1/auth/users/{self.admin.pk}/")
        self.assertEqual(delete.status_code, 404)
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_active)
        self.assertTrue(self.admin.is_superuser)

    def test_administrator_can_update_user_roles(self):
        user = User.objects.create_user(
            username="hr_editor",
            email="hr-editor@example.test",
            password="A-strong-user-password-2026",
        )
        response = self.client.patch(
            f"/api/v1/auth/users/{user.pk}/",
            {"roles": ["HR Manager"]},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        user.refresh_from_db()
        self.assertTrue(user.groups.filter(name=get_role_group_name("HR Manager")).exists())

    def test_delete_deactivates_user_instead_of_removing_record(self):
        user = User.objects.create_user(
            username="disabled_user",
            email="disabled@example.test",
            password="A-strong-user-password-2026",
        )
        response = self.client.delete(f"/api/v1/auth/users/{user.pk}/")
        self.assertEqual(response.status_code, 204)
        user.refresh_from_db()
        self.assertFalse(user.is_active)

    def test_regular_user_cannot_manage_users(self):
        regular = User.objects.create_user(
            username="regular_user",
            email="regular@example.test",
            password="A-strong-user-password-2026",
        )
        self.client.force_authenticate(regular)
        response = self.client.get("/api/v1/auth/users/")
        self.assertEqual(response.status_code, 403)


class PasswordSessionLoginTests(APITestCase):
    def setUp(self):
        from rest_framework.test import APIClient

        self.client = APIClient(enforce_csrf_checks=True)
        self.user = User.objects.create_user(
            username="panel_admin",
            email="panel-admin@example.test",
            password="A-strong-admin-password-2026",
            is_staff=True,
            email_verified=True,
        )
        csrf_response = self.client.get("/api/v1/auth/csrf/")
        self.assertEqual(csrf_response.status_code, 200)
        self.csrf_token = csrf_response.data["csrf_token"]

    def test_password_login_requires_csrf(self):
        response = self.client.post(
            "/api/v1/auth/login/",
            {"username": "panel_admin", "password": "A-strong-admin-password-2026"},
            format="json",
        )
        self.assertEqual(response.status_code, 403)

    def test_password_login_creates_secure_session_and_returns_rotated_csrf(self):
        response = self.client.post(
            "/api/v1/auth/login/",
            {"username": "panel_admin", "password": "A-strong-admin-password-2026"},
            format="json",
            HTTP_X_CSRFTOKEN=self.csrf_token,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("csrf_token", response.data["data"])
        self.assertIn("_auth_user_id", self.client.session)

        profile = self.client.get("/api/v1/auth/profile/")
        self.assertEqual(profile.status_code, 200)

        logout = self.client.post(
            "/api/v1/auth/logout/",
            {},
            format="json",
            HTTP_X_CSRFTOKEN=response.data["data"]["csrf_token"],
        )
        self.assertEqual(logout.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)


class RemovedOTPAuthenticationTests(APITestCase):
    def test_otp_request_endpoint_no_longer_exists(self):
        response = self.client.post(
            "/api/v1/auth/otp/request/",
            {"phone_number": "+989121234567", "purpose": "login"},
            format="json",
        )
        self.assertEqual(response.status_code, 404)

    def test_otp_verify_endpoint_no_longer_exists(self):
        response = self.client.post(
            "/api/v1/auth/otp/verify/",
            {
                "phone_number": "+989121234567",
                "purpose": "login",
                "code": "123456",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 404)


class PasswordRegistrationTests(APITestCase):
    def setUp(self):
        cache.clear()

    def test_user_can_register_with_username_email_and_password(self):
        response = self.client.post(
            "/api/v1/auth/register/",
            {
                "username": "new_applicant",
                "email": "new-applicant@example.test",
                "password": "A-strong-new-password-2026!",
                "password_confirm": "A-strong-new-password-2026!",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        user = User.objects.get(username="new_applicant")
        self.assertTrue(user.check_password("A-strong-new-password-2026!"))
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertFalse(user.email_verified)

    def test_registration_rejects_mismatched_passwords(self):
        response = self.client.post(
            "/api/v1/auth/register/",
            {
                "username": "new_applicant",
                "email": "new-applicant@example.test",
                "password": "A-strong-new-password-2026!",
                "password_confirm": "A-different-password-2026!",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(User.objects.filter(username="new_applicant").exists())

    def test_registration_rejects_duplicate_email_case_insensitively(self):
        User.objects.create_user(
            username="existing_user",
            email="existing@example.test",
            password="A-strong-existing-password-2026!",
        )
        response = self.client.post(
            "/api/v1/auth/register/",
            {
                "username": "another_user",
                "email": "EXISTING@example.test",
                "password": "A-strong-new-password-2026!",
                "password_confirm": "A-strong-new-password-2026!",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 400)


from django.core import mail
from django.test import override_settings
from apps.accounts.email_verification import send_verification_email, send_password_reset_email


class AccountEmailLinkTests(APITestCase):
    @override_settings(
        EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
        EMAIL_VERIFICATION_URL="https://ravand.example/verify-email",
        PASSWORD_RESET_URL="https://ravand.example/reset-password",
    )
    def test_verification_email_uses_configured_frontend_url(self):
        user = User.objects.create_user(
            username="mail_user",
            email="mail-user@example.test",
            password="A-strong-mail-password-2026!",
        )
        self.assertTrue(send_verification_email(user))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("https://ravand.example/verify-email?uid=", mail.outbox[0].body)

    @override_settings(
        EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
        PASSWORD_RESET_URL="https://ravand.example/reset-password",
    )
    def test_password_reset_email_uses_configured_frontend_url(self):
        user = User.objects.create_user(
            username="reset_mail_user",
            email="reset-mail-user@example.test",
            password="A-strong-reset-password-2026!",
            email_verified=True,
        )
        self.assertTrue(send_password_reset_email(user))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("https://ravand.example/reset-password?uid=", mail.outbox[0].body)


class PasswordChangeRevokesJWTTests(APITestCase):
    def test_password_change_invalidates_previously_issued_access_token(self):
        from apps.accounts.authentication import get_tokens_for_user

        user = User.objects.create_user(
            username="jwt_password_user",
            email="jwt-password@example.test",
            password="A-strong-before-password-2026!",
            email_verified=True,
        )
        tokens = get_tokens_for_user(user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {tokens['access']}"
        )
        self.assertEqual(
            self.client.get("/api/v1/auth/profile/").status_code,
            200,
        )

        user.set_password("A-strong-after-password-2026!")
        user.save(update_fields=["password"])

        response = self.client.get("/api/v1/auth/profile/")
        self.assertEqual(response.status_code, 401)


class DirectorProfileRoleTests(APITestCase):
    def setUp(self):
        self.director = User.objects.create_superuser(
            username="primary_director",
            email="director@example.test",
            password="A-strong-director-password-2026!",
        )
        self.regular_user = User.objects.create_user(
            username="ordinary_member",
            email="member@example.test",
            password="A-strong-member-password-2026!",
        )

    def test_primary_director_profile_exposes_director_role(self):
        self.client.force_authenticate(user=self.director)
        response = self.client.get("/api/v1/auth/profile/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["roles"], ["Director"])

    def test_profile_updates_cannot_remove_primary_director_access(self):
        self.client.force_authenticate(user=self.director)
        response = self.client.patch(
            "/api/v1/auth/profile/",
            {"first_name": "Primary", "roles": [], "is_superuser": False},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.director.refresh_from_db()
        self.assertTrue(self.director.is_superuser)
        self.assertEqual(response.data["roles"], ["Director"])

    def test_ordinary_user_profile_does_not_claim_staff_access(self):
        self.client.force_authenticate(user=self.regular_user)
        response = self.client.get("/api/v1/auth/profile/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["roles"], [])
