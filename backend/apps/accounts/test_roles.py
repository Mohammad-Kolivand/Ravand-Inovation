from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import TestCase

from apps.accounts.roles import ROLE_DEFINITIONS, get_role_group_name


class RoleGroupSyncTests(TestCase):
    def setUp(self):
        call_command("sync_roles", verbosity=0)

    def test_only_the_three_staff_roles_are_defined(self):
        self.assertEqual(set(ROLE_DEFINITIONS), {"Director", "Content Admin", "HR Manager"})
        for role in ROLE_DEFINITIONS:
            self.assertTrue(Group.objects.filter(name=get_role_group_name(role)).exists())

    def test_director_receives_full_administrative_permissions(self):
        group = Group.objects.get(name=get_role_group_name("Director"))
        self.assertTrue(group.permissions.filter(content_type__app_label="accounts").exists())
        self.assertTrue(group.permissions.filter(content_type__app_label="careers").exists())
        self.assertTrue(group.permissions.filter(content_type__app_label="media_manager").exists())

    def test_content_admin_is_limited_to_content_apps(self):
        group = Group.objects.get(name=get_role_group_name("Content Admin"))
        self.assertTrue(group.permissions.filter(content_type__app_label="products").exists())
        self.assertTrue(group.permissions.filter(content_type__app_label="media_manager").exists())
        self.assertFalse(group.permissions.filter(content_type__app_label="accounts").exists())
        self.assertFalse(group.permissions.filter(content_type__app_label="careers").exists())

    def test_hr_is_limited_to_recruitment_and_contact(self):
        group = Group.objects.get(name=get_role_group_name("HR Manager"))
        self.assertTrue(group.permissions.filter(content_type__app_label="careers").exists())
        self.assertTrue(group.permissions.filter(content_type__app_label="contact").exists())
        self.assertFalse(group.permissions.filter(content_type__app_label="products").exists())
        self.assertFalse(group.permissions.filter(content_type__app_label="accounts").exists())

    def test_sync_command_is_idempotent(self):
        initial_count = Group.objects.count()
        call_command("sync_roles", verbosity=0)
        self.assertEqual(Group.objects.count(), initial_count)
