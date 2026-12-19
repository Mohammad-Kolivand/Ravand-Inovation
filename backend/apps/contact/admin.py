from django.contrib import admin

from .models import ContactMessage


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("subject", "name", "email", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("name", "email", "phone_number", "subject", "message")
    readonly_fields = (
        "name",
        "email",
        "phone_number",
        "subject",
        "message",
        "privacy_consent_at",
        "privacy_notice_version",
        "created_at",
        "updated_at",
    )
