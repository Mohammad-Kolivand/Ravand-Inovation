from rest_framework.permissions import BasePermission


class IsAdminUser(BasePermission):
    """Allow access only to authenticated Django staff or superuser accounts."""

    message = "Administrator access is required."

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and (user.is_staff or user.is_superuser)
        )


class HasRavandRole(BasePermission):
    """
    Allow access to users belonging to one of the required Ravand roles.

    Views must define:
        required_roles = ["Administrator", "Product Manager"]
    """

    message = "You do not have the required administrator role."

    def has_permission(self, request, view):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        if user.is_superuser:
            return True

        required_roles = getattr(view, "required_roles", [])

        if not required_roles:
            return False

        from apps.accounts.roles import get_role_group_name

        group_names = [
            get_role_group_name(role)
            for role in required_roles
        ]

        return user.groups.filter(name__in=group_names).exists()
