from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth import get_user_model

User = get_user_model()


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'phone_number', 'email', 'is_staff', 'is_superuser', 'must_change_password', 'last_login']
    list_filter = ['is_staff', 'is_superuser', 'must_change_password']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Contact Information', {'fields': ('phone_number', 'phone_verified_at')}),
        ('Additional Info', {'fields': ('must_change_password', 'last_login_ip', 'failed_login_attempts', 'locked_until')}),
    )
