from django.conf import settings
from django.utils import timezone
from rest_framework import serializers

from .models import JobApplication, JobPosting
from .services import scan_resume
from .validators import validate_resume_pdf


class JobPostingSerializer(serializers.ModelSerializer):
    is_open = serializers.BooleanField(read_only=True)

    class Meta:
        model = JobPosting
        fields = [
            "id", "title", "slug", "department", "location", "employment_type",
            "description", "responsibilities", "requirements", "status",
            "published_at", "closes_at", "is_open", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "slug", "published_at", "created_at", "updated_at"]


class PublicJobPostingSerializer(serializers.ModelSerializer):
    is_open = serializers.BooleanField(read_only=True)

    class Meta:
        model = JobPosting
        fields = [
            "id", "title", "slug", "department", "location", "employment_type",
            "description", "responsibilities", "requirements", "published_at",
            "closes_at", "is_open",
        ]
        read_only_fields = fields


class JobApplicationCreateSerializer(serializers.ModelSerializer):
    privacy_notice_version = serializers.CharField(write_only=True, max_length=32)
    privacy_consent = serializers.BooleanField(write_only=True)
    resume = serializers.FileField(write_only=True)

    class Meta:
        model = JobApplication
        fields = ["full_name", "email", "cover_letter", "resume", "privacy_consent", "privacy_notice_version"]

    def validate_resume(self, value):
        validate_resume_pdf(value)
        self._scan_status = scan_resume(value)
        return value

    def validate_privacy_notice_version(self, value):
        if value != settings.RECRUITMENT_PRIVACY_NOTICE_VERSION:
            raise serializers.ValidationError(
                "The recruitment privacy notice has changed. Please review the current notice."
            )
        return value

    def validate_privacy_consent(self, value):
        if not value:
            raise serializers.ValidationError(
                "Consent to the recruitment privacy notice is required."
            )
        return value

    def validate(self, attrs):
        user = self.context["request"].user
        job = self.context["job"]
        if JobApplication.objects.filter(job=job, applicant=user).exists():
            raise serializers.ValidationError(
                {"job": "You have already applied for this position."}
            )
        if not user.phone_verified_at:
            raise serializers.ValidationError(
                {"phone": "A verified phone number is required to apply."}
            )
        if not user.phone_number:
            raise serializers.ValidationError(
                {"phone": "Add and verify a phone number before applying."}
            )
        attrs["phone_number"] = user.phone_number
        return attrs

    def create(self, validated_data):
        validated_data.pop("privacy_consent")
        request = self.context["request"]
        job = self.context["job"]
        validated_data["applicant"] = request.user
        validated_data["job"] = job
        validated_data["privacy_consent_at"] = timezone.now()
        validated_data["scan_status"] = getattr(self, "_scan_status", "pending")
        return JobApplication.objects.create(**validated_data)


class ApplicantApplicationSerializer(serializers.ModelSerializer):
    job = serializers.CharField(source="job.title", read_only=True)

    class Meta:
        model = JobApplication
        fields = ["id", "job", "status", "scan_status", "submitted_at"]
        read_only_fields = fields


class AdminApplicationSerializer(serializers.ModelSerializer):
    job_title = serializers.CharField(source="job.title", read_only=True)
    applicant_id = serializers.UUIDField(read_only=True)

    class Meta:
        model = JobApplication
        fields = [
            "id", "job", "job_title", "applicant_id", "full_name", "email",
            "phone_number", "cover_letter", "status", "scan_status",
            "submitted_at", "reviewed_by", "reviewed_at", "internal_note",
        ]
        read_only_fields = fields


class ApplicationReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobApplication
        fields = ["status", "internal_note"]

    def validate_status(self, value):
        current = self.instance.status
        allowed = {
            JobApplication.Status.SUBMITTED: {
                JobApplication.Status.REVIEWING,
                JobApplication.Status.REJECTED,
            },
            JobApplication.Status.REVIEWING: {
                JobApplication.Status.SHORTLISTED,
                JobApplication.Status.REJECTED,
            },
            JobApplication.Status.SHORTLISTED: {
                JobApplication.Status.HIRED,
                JobApplication.Status.REJECTED,
            },
            JobApplication.Status.REJECTED: set(),
            JobApplication.Status.HIRED: set(),
        }
        if value != current and value not in allowed.get(current, set()):
            raise serializers.ValidationError(
                "This application status transition is not allowed."
            )
        return value

    def update(self, instance, validated_data):
        instance.status = validated_data.get("status", instance.status)
        instance.internal_note = validated_data.get("internal_note", instance.internal_note)
        instance.reviewed_by = self.context["request"].user
        instance.reviewed_at = timezone.now()
        instance.save(update_fields=[
            "status", "internal_note", "reviewed_by", "reviewed_at", "updated_at"
        ])
        return instance


class DashboardSummarySerializer(serializers.Serializer):
    open_jobs = serializers.IntegerField()
    total_jobs = serializers.IntegerField()
    total_applications = serializers.IntegerField()
    pending_scan = serializers.IntegerField()
    submitted = serializers.IntegerField()
    reviewing = serializers.IntegerField()
    shortlisted = serializers.IntegerField()
