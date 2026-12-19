import logging
import os

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.password_validation import validate_password
from django.core.mail import send_mail
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from drf_spectacular.utils import extend_schema
from rest_framework import permissions, serializers, status
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

User = get_user_model()
logger = logging.getLogger(__name__)


class VerifyEmailSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()


class ResendVerificationSerializer(serializers.Serializer):
    email = serializers.EmailField()


class EmailVerificationMessageSerializer(serializers.Serializer):
    success = serializers.BooleanField()
    message = serializers.CharField()


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, validators=[validate_password])


def send_verification_email(user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    base_url = os.environ.get(
        "EMAIL_VERIFICATION_URL",
        "http://localhost:3000/verify-email",
    ).rstrip("/")
    verification_url = f"{base_url}?uid={uid}&token={token}"
    try:
        send_mail(
            subject="Verify your Ravand account",
            message=(
                "Welcome to Ravand. Verify your email address using this link:\\n\\n"
                f"{verification_url}\\n\\n"
                "If you did not create this account, you can ignore this email."
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
        return True
    except Exception:
        logger.exception("Could not send account verification email to user %s", user.pk)
        return False


def send_password_reset_email(user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    base_url = os.environ.get(
        "PASSWORD_RESET_URL",
        "http://localhost:3000/reset-password",
    ).rstrip("/")
    reset_url = f"{base_url}?uid={uid}&token={token}"
    try:
        send_mail(
            subject="Reset your Ravand password",
            message=(
                "A password reset was requested for your Ravand account. "
                "Use this link to choose a new password:\\n\\n"
                f"{reset_url}\\n\\n"
                "If you did not request this, you can ignore this email."
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
        return True
    except Exception:
        logger.exception("Could not send password reset email to user %s", user.pk)
        return False


class PasswordResetRequestView(APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "registration"
    serializer_class = PasswordResetRequestSerializer

    @extend_schema(request=PasswordResetRequestSerializer, responses={200: EmailVerificationMessageSerializer})
    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = User.objects.filter(
            email__iexact=serializer.validated_data["email"],
            is_active=True,
            email_verified=True,
        ).first()
        if user:
            send_password_reset_email(user)
        return Response({
            "success": True,
            "message": "If an eligible account exists, password reset instructions will be sent.",
        })


class PasswordResetConfirmView(APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "registration"
    serializer_class = PasswordResetConfirmSerializer

    @extend_schema(request=PasswordResetConfirmSerializer, responses={200: EmailVerificationMessageSerializer, 400: EmailVerificationMessageSerializer})
    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            user_id = force_str(urlsafe_base64_decode(serializer.validated_data["uid"]))
            user = User.objects.get(pk=user_id, is_active=True)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return Response(
                {"success": False, "message": "Invalid or expired password reset link."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not user.email_verified or not default_token_generator.check_token(
            user, serializer.validated_data["token"]
        ):
            return Response(
                {"success": False, "message": "Invalid or expired password reset link."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.set_password(serializer.validated_data["new_password"])
        user.save(update_fields=["password"])
        return Response({"success": True, "message": "Password changed successfully."})


class VerifyEmailView(APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]
    serializer_class = VerifyEmailSerializer

    @extend_schema(
        request=VerifyEmailSerializer,
        responses={200: EmailVerificationMessageSerializer, 400: EmailVerificationMessageSerializer},
    )
    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            user_id = force_str(urlsafe_base64_decode(serializer.validated_data["uid"]))
            user = User.objects.get(pk=user_id)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return Response(
                {"success": False, "message": "Invalid or expired verification link."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if user.email_verified:
            return Response(
                {"success": True, "message": "Email address is already verified."}
            )

        if not default_token_generator.check_token(user, serializer.validated_data["token"]):
            return Response(
                {"success": False, "message": "Invalid or expired verification link."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.email_verified = True
        user.save(update_fields=["email_verified"])
        return Response(
            {"success": True, "message": "Email address verified successfully."}
        )


class ResendVerificationEmailView(APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "registration"
    serializer_class = ResendVerificationSerializer

    @extend_schema(
        request=ResendVerificationSerializer,
        responses={200: EmailVerificationMessageSerializer},
    )
    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]

        user = User.objects.filter(
            email__iexact=email,
            email_verified=False,
            is_active=True,
        ).first()
        if user:
            send_verification_email(user)

        return Response(
            {
                "success": True,
                "message": "If the account needs verification, an email will be sent.",
            }
        )
