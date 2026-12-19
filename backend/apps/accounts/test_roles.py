from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import TestCase

from apps.accounts.roles import (
    ROLE_DEFINITIONS,
    get_role_group_name,
)


class RoleGroupSyncTests(TestCase):

    def setUp(self):
        call_command("sync_roles", verbosity=0)

    def test_all_defined_roles_are_created(self):
        for role in ROLE_DEFINITIONS:
            self.assertTrue(
                Group.objects.filter(
                    name=get_role_group_name(role)
                ).exists()
            )

    def test_super_administrator_is_not_a_regular_group(self):
        self.assertNotIn(
            "Super Administrator",
            ROLE_DEFINITIONS,
        )

        self.assertFalse(
            Group.objects.filter(
                name=get_role_group_name("Super Administrator")
            ).exists()
        )

    def test_administrator_does_not_receive_account_permissions(self):
        group = Group.objects.get(
            name=get_role_group_name("Administrator")
        )

        restricted_apps = [
            "accounts",
            "otp",
            "audit_logs",
        ]

        self.assertFalse(
            group.permissions.filter(
                content_type__app_label__in=restricted_apps
            ).exists()
        )

    def test_sync_command_is_idempotent(self):
        initial_count = Group.objects.count()

        call_command("sync_roles", verbosity=0)

        self.assertEqual(
            Group.objects.count(),
            initial_count,
        )
