from django.contrib import admin

from .models import JobApplication, JobPosting


@admin.register(JobPosting)
class JobPostingAdmin(admin.ModelAdmin):
    list_display = ["title", "department", "employment_type", "status", "closes_at"]
    list_filter = ["status", "employment_type", "department"]
    search_fields = ["title", "department", "location"]
    readonly_fields = ["created_at", "updated_at", "published_at"]
    prepopulated_fields = {"slug": ("title",)}


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ["full_name", "job", "status", "scan_status", "submitted_at"]
    list_filter = ["status", "scan_status", "submitted_at"]
    search_fields = ["full_name", "email", "phone_number", "job__title"]
    readonly_fields = [
        "id", "job", "applicant", "full_name", "email", "phone_number",
        "cover_letter", "resume_reference", "status", "scan_status",
        "privacy_consent_at", "submitted_at", "reviewed_by", "reviewed_at",
        "internal_note", "created_at", "updated_at",
    ]
    fields = readonly_fields

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.display(description="Private resume reference")
    def resume_reference(self, obj):
        return "Available through the protected resume download API." if obj.resume else "No file"
