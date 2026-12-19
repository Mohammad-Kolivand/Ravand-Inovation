from rest_framework.permissions import BasePermission


class IsAdminUser(BasePermission):
    """Allow access only to the primary Director account."""

    message = "Director access is required."

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and (
                user.is_superuser
                or user.groups.filter(
                    name__in=["Ravand | Director", "Ravand | Administrator"]
                ).exists()
            )
        )


class HasRavandRole(BasePermission):
    """Allow access to the configured Ravand role; Director has system-wide API authority."""

    message = "You do not have the required administrator role."

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if user.is_superuser or user.groups.filter(
            name__in=["Ravand | Director", "Ravand | Administrator"]
        ).exists():
            return True

        required_roles = getattr(view, "required_roles", [])
        if not required_roles:
            return False

        from apps.accounts.roles import get_role_group_name
        group_names = [get_role_group_name(role) for role in required_roles]
        return user.groups.filter(name__in=group_names).exists()
