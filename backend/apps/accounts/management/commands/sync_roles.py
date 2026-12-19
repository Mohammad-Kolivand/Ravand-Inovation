from django.apps import apps
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand
from django.db.models import Q

from apps.accounts.roles import (
    ROLE_DEFINITIONS,
    get_role_group_name,
)


class Command(BaseCommand):
    help = "Create and synchronize Ravand administrator roles."

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Preview role permissions without changing the database.",
        )

    def handle(self, *args, **options):
        dry_run = options["dry_run"]

        installed_labels = {
            app_config.label
            for app_config in apps.get_app_configs()
        }

        for role, app_labels in ROLE_DEFINITIONS.items():
            group_name = get_role_group_name(role)

            available_labels = [
                label
                for label in app_labels
                if label in installed_labels
            ]

            missing_labels = [
                label
                for label in app_labels
                if label not in installed_labels
            ]

            permission_filter = Q()

            for prefix in ("add_", "change_", "delete_", "view_"):
                permission_filter |= Q(codename__startswith=prefix)

            permissions = Permission.objects.filter(
                content_type__app_label__in=available_labels,
            ).filter(permission_filter).distinct()

            self.stdout.write(f"\nRole: {role}")
            self.stdout.write(f"Group: {group_name}")
            self.stdout.write(
                f"Available apps: {', '.join(available_labels) or 'None'}"
            )
            self.stdout.write(
                f"Permissions: {permissions.count()}"
            )

            if missing_labels:
                self.stdout.write(
                    self.style.WARNING(
                        f"Apps not installed yet: {', '.join(missing_labels)}"
                    )
                )

            if dry_run:
                continue

            group, created = Group.objects.get_or_create(
                name=group_name
            )

            group.permissions.set(permissions)

            action = "Created" if created else "Updated"

            self.stdout.write(
                self.style.SUCCESS(
                    f"{action}: {group_name}"
                )
            )

        if dry_run:
            self.stdout.write(
                self.style.WARNING(
                    "\nDry run completed. No database changes were made."
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    "\nRavand roles synchronized successfully."
                )
            )
