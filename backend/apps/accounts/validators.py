from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import serializers

User = get_user_model()


class Argon2PasswordValidator:
    def validate(self, password, user=None):
        if len(password) < 10:
            raise serializers.ValidationError(
                'Password must be at least 10 characters long.'
            )
        if password.lower().startswith('password'):
            raise serializers.ValidationError(
                'Password must not start with "password".'
            )

    def get_help_text(self):
        return 'Your password must be at least 10 characters long.'
