from rest_framework.permissions import BasePermission
from apps.accounts.roles import get_role_group_name

CONTENT_ALIASES = {"Content Manager", "Product Manager", "SEO Manager"}


def user_has_ravand_role(user, required_roles):
    if not user or not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    if not required_roles:
        return False
    assigned = {
        name.removeprefix("Ravand | ")
        for name in user.groups.values_list("name", flat=True)
        if name.startswith("Ravand | ")
    }
    assigned.discard("Director")
    assigned.discard("Administrator")
    return bool(assigned.intersection(required_roles))


class IsAdminUser(BasePermission):
    message = "Director access is required."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_superuser)


class HasRavandRole(BasePermission):
    message = "You do not have the required role."

    def has_permission(self, request, view):
        return user_has_ravand_role(request.user, getattr(view, "required_roles", []))
