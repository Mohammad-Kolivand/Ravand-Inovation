import uuid

from django.contrib.auth import get_user_model, login, logout
from django.core.exceptions import ValidationError as DjangoValidationError
from django.middleware.csrf import get_token, rotate_token
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie
from django.utils.decorators import method_decorator

from drf_spectacular.utils import extend_schema
from rest_framework import permissions, serializers, status
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.audit_logs.services import AuditLogService
from apps.otp.models import OTPPurpose
from apps.otp.services.otp_service import OTPService

from .serializers import UserSerializer
from .authentication import CSRFEnforcedSessionAuthentication

User = get_user_model()


class OTPRequestSerializer(serializers.Serializer):
    phone_number = serializers.RegexField(
        regex=r"^\+[1-9]\d{7,14}$",
        max_length=16,
    )
    purpose = serializers.ChoiceField(
        choices=[
            (OTPPurpose.LOGIN, "Login"),
            (OTPPurpose.REGISTRATION, "Registration"),
            (OTPPurpose.PHONE_VERIFICATION, "Phone verification"),
        ]
    )


class OTPVerifySerializer(serializers.Serializer):
    phone_number = serializers.RegexField(
        regex=r"^\+[1-9]\d{7,14}$",
        max_length=16,
    )
    purpose = serializers.ChoiceField(
        choices=[
            (OTPPurpose.LOGIN, "Login"),
            (OTPPurpose.REGISTRATION, "Registration"),
            (OTPPurpose.PHONE_VERIFICATION, "Phone verification"),
        ]
    )
    code = serializers.RegexField(regex=r"^\d{6}$")


def get_client_ip(request):
    # REMOTE_ADDR is used rather than trusting arbitrary forwarded headers.
    return request.META.get("REMOTE_ADDR")


@method_decorator(ensure_csrf_cookie, name='dispatch')
class CSRFTokenView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    @extend_schema(
        responses={
            200: {
                "type": "object",
                "properties": {
                    "success": {"type": "boolean"},
                    "csrf_token": {"type": "string"},
                },
            }
        }
    )
    def get(self, request):
        return Response({
            "success": True,
            "csrf_token": get_token(request),
        })


class OTPRequestView(APIView):
    authentication_classes = [CSRFEnforcedSessionAuthentication]
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "otp_request"

    @extend_schema(request=OTPRequestSerializer)
    def post(self, request):
        serializer = OTPRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        phone_number = serializer.validated_data["phone_number"]
        purpose = serializer.validated_data["purpose"]

        if purpose == OTPPurpose.PHONE_VERIFICATION:
            if not request.user.is_authenticated:
                return Response(
                    {
                        "success": False,
                        "message": "Authentication is required.",
                    },
                    status=status.HTTP_401_UNAUTHORIZED,
                )

            if request.user.phone_number != phone_number:
                return Response(
                    {
                        "success": False,
                        "message": "The phone number does not match your account.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if request.user.is_phone_verified:
                return Response(
                    {
                        "success": False,
                        "message": "This phone number is already verified.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

        try:
            OTPService.request_code(
                phone_number=phone_number,
                purpose=purpose,
                request=request,
            )
        except DjangoValidationError as exc:
            message = (
                exc.messages[0]
                if getattr(exc, "messages", None)
                else "Unable to request a verification code."
            )
            return Response(
                {"success": False, "message": message},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )
        except Exception:
            # Do not expose SMS provider details or secrets to API clients.
            return Response(
                {
                    "success": False,
                    "message": "Unable to send the verification code right now.",
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        return Response(
            {
                "success": True,
                "message": "If the request is eligible, a verification code will be sent.",
            },
            status=status.HTTP_200_OK,
        )


class OTPVerifyView(APIView):
    authentication_classes = [CSRFEnforcedSessionAuthentication]
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "otp_verify"

    @extend_schema(request=OTPVerifySerializer)
    def post(self, request):
        serializer = OTPVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        phone_number = serializer.validated_data["phone_number"]
        purpose = serializer.validated_data["purpose"]
        code = serializer.validated_data["code"]

        if purpose == OTPPurpose.PHONE_VERIFICATION:
            if not request.user.is_authenticated:
                return Response(
                    {
                        "success": False,
                        "message": "Authentication is required.",
                    },
                    status=status.HTTP_401_UNAUTHORIZED,
                )

            if request.user.phone_number != phone_number:
                return Response(
                    {
                        "success": False,
                        "message": "The phone number does not match your account.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

        if not OTPService.verify_code(phone_number, purpose, code):
            return Response(
                {
                    "success": False,
                    "message": "The verification code is invalid or expired.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if purpose == OTPPurpose.PHONE_VERIFICATION:
            user = request.user
            user.phone_verified_at = timezone.now()
            user.save(update_fields=["phone_verified_at"])

            return Response({
                "success": True,
                "data": UserSerializer(user).data,
                "message": "Phone number verified successfully.",
            })

        if purpose == OTPPurpose.REGISTRATION:
            if User.objects.filter(phone_number=phone_number).exists():
                return Response(
                    {
                        "success": False,
                        "message": "This phone number cannot be registered.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            username = f"phone_{uuid.uuid4().hex}"

            user = User.objects.create_user(
                username=username,
                phone_number=phone_number,
                is_active=True,
            )
            user.phone_verified_at = timezone.now()
            user.save(update_fields=["phone_verified_at"])

            action = "REGISTER"

        else:
            try:
                user = User.objects.get(phone_number=phone_number)
            except User.DoesNotExist:
                return Response(
                    {
                        "success": False,
                        "message": "The verification code is invalid or expired.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if not user.is_active:
                return Response(
                    {
                        "success": False,
                        "message": "This account is unavailable.",
                    },
                    status=status.HTTP_403_FORBIDDEN,
                )

            if user.is_locked():
                return Response(
                    {
                        "success": False,
                        "message": "This account is temporarily locked.",
                    },
                    status=status.HTTP_423_LOCKED,
                )

            if user.phone_verified_at is None:
                user.phone_verified_at = timezone.now()

            action = "LOGIN"

        user.reset_failed_attempts()
        user.last_login_ip = get_client_ip(request)
        user.save(update_fields=["last_login_ip", "phone_verified_at"])

        # Explicit backend is required because the user was retrieved
        # directly rather than authenticated with a password backend.
        login(
            request._request,
            user,
            backend="django.contrib.auth.backends.ModelBackend",
        )
        rotate_token(request._request)

        AuditLogService.log(
            user=user,
            action=action,
            details={"method": "phone_otp"},
            request=request._request,
        )

        return Response({
            "success": True,
            "data": {
                "user": UserSerializer(user).data,
                "csrf_token": get_token(request._request),
            },
            "message": (
                "Registration and login successful."
                if action == "REGISTER"
                else "Login successful."
            ),
        })


class SessionLogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user

        AuditLogService.log(
            user=user,
            action="LOGOUT",
            details={"method": "session"},
            request=request._request,
        )

        logout(request._request)

        return Response({
            "success": True,
            "message": "Logout successful.",
        })
