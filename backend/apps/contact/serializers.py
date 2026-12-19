from django.conf import settings
from django.utils import timezone
from rest_framework import serializers
from .models import ContactMessage


class ContactMessageCreateSerializer(serializers.ModelSerializer):
    privacy_consent = serializers.BooleanField(write_only=True)
    privacy_notice_version = serializers.CharField(write_only=True, max_length=32)

    class Meta:
        model = ContactMessage
        fields = ["name", "email", "phone_number", "subject", "message", "privacy_consent", "privacy_notice_version"]

    def validate_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Name is required.")
        return value

    def validate_subject(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Subject is required.")
        return value

    def validate_message(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Message is required.")
        return value

    def validate_privacy_consent(self, value):
        if not value:
            raise serializers.ValidationError("Consent to the privacy notice is required.")
        return value

    def validate_privacy_notice_version(self, value):
        if value != settings.CONTACT_PRIVACY_NOTICE_VERSION:
            raise serializers.ValidationError("The privacy notice has changed. Please review it.")
        return value

    def create(self, validated_data):
        validated_data.pop("privacy_consent")
        validated_data["privacy_consent_at"] = timezone.now()
        return ContactMessage.objects.create(**validated_data)


class ConsultationCreateSerializer(ContactMessageCreateSerializer):
    activity_domain = serializers.ChoiceField(choices=ContactMessage.ActivityDomain.choices)

    class Meta(ContactMessageCreateSerializer.Meta):
        fields = ContactMessageCreateSerializer.Meta.fields + ["activity_domain"]

    def create(self, validated_data):
        validated_data["request_type"] = ContactMessage.RequestType.CONSULTATION
        return super().create(validated_data)


class AdminContactMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = ["id", "name", "email", "phone_number", "subject", "message", "request_type", "activity_domain", "status", "internal_note", "privacy_consent_at", "privacy_notice_version", "created_at", "updated_at"]
        read_only_fields = ["id", "name", "email", "phone_number", "subject", "message", "request_type", "activity_domain", "privacy_consent_at", "privacy_notice_version", "created_at", "updated_at"]


class ContactPrivacyNoticeVersionSerializer(serializers.Serializer):
    version = serializers.CharField()
