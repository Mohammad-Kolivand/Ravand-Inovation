from rest_framework.permissions import BasePermission

from apps.accounts.roles import get_role_group_name


def user_has_ravand_role(user, required_roles):
    if not user or not user.is_authenticated:
        return False

    if user.is_superuser:
        return True

    if not required_roles:
        return False

    group_names = [
        get_role_group_name(role)
        for role in required_roles
    ]

    return user.groups.filter(name__in=group_names).exists()


class IsAdminUser(BasePermission):
    """
    Legacy permission for staff and superuser accounts.
    """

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
    Check whether the user belongs to one of the roles
    declared on the API view.
    """

    message = "You do not have the required administrator role."

    def has_permission(self, request, view):
        required_roles = getattr(view, "required_roles", [])

        return user_has_ravand_role(
            request.user,
            required_roles,
        )
