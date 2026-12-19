from django.contrib import admin

from .models import OTPChallenge


@admin.register(OTPChallenge)
class OTPChallengeAdmin(admin.ModelAdmin):
    list_display = (
        "phone_number",
        "purpose",
        "created_at",
        "expires_at",
        "attempts",
        "consumed_at",
    )

    list_filter = ("purpose", "created_at")
    exclude = ("code_hash",)
    search_fields = ("phone_number",)
    readonly_fields = (
        "id",
        "phone_number",
        "purpose",
        "created_at",
        "expires_at",
        "consumed_at",
        "attempts",
        "max_attempts",
        "requested_ip",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser
