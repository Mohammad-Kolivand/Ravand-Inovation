from apps.core.permissions import user_has_ravand_role


class PublishedPublicReadMixin:
    """
    Public users can only read published and non-deleted content.

    Authorized content managers can also access drafts
    according to the roles configured on their API views.
    """

    def get_queryset(self):
        queryset = super().get_queryset()

        request = getattr(self, "request", None)

        if request is None or request.method != "GET":
            return queryset

        user = getattr(request, "user", None)

        if not user or not user.is_authenticated:
            authorized_to_view_drafts = False
        else:
            required_roles = getattr(self, "required_roles", [])

            authorized_to_view_drafts = (
                user.is_staff
                or user_has_ravand_role(user, required_roles)
            )

        if authorized_to_view_drafts:
            return queryset

        model_fields = {
            field.name
            for field in queryset.model._meta.get_fields()
        }

        if "status" in model_fields:
            queryset = queryset.filter(status="published")

        if "is_deleted" in model_fields:
            queryset = queryset.filter(is_deleted=False)

        return queryset
