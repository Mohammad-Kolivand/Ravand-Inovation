from django.contrib.auth import get_user_model, login

from django.middleware.csrf import get_token, rotate_token

from drf_spectacular.utils import extend_schema
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, permissions, status, filters
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from apps.audit_logs.services import AuditLogService
from apps.core.permissions import HasRavandRole

from .authentication import CSRFProtectedSessionAuthentication, get_tokens_for_user
from .email_verification import send_verification_email
from .serializers import (
    APIMessageResponseSerializer,
    ChangePasswordSerializer,
    LoginResponseSerializer,
    LoginSerializer,
    RegisterSerializer,
    RegisterResponseSerializer,
    LogoutRequestSerializer,
    UpdateProfileSerializer,
    AdminUserCreateSerializer,
    AdminUserSerializer,
    UserSerializer,
)

User = get_user_model()


class RegisterView(APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "registration"
    serializer_class = RegisterSerializer

    @extend_schema(
        request=RegisterSerializer,
        responses={
            201: RegisterResponseSerializer,
            400: APIMessageResponseSerializer,
        },
    )
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        send_verification_email(user)

        AuditLogService.log(
            user=user,
            action="REGISTER",
            details={"ip": request.META.get("REMOTE_ADDR")},
            request=request,
        )

        return Response(
            {
                "success": True,
                "data": UserSerializer(user).data,
                "message": "Account created. Check your email to verify your address before logging in.",
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    authentication_classes = [CSRFProtectedSessionAuthentication]
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"
    serializer_class = LoginSerializer

    @extend_schema(
        request=LoginSerializer,
        responses={
            200: LoginResponseSerializer,
            400: APIMessageResponseSerializer,
            401: APIMessageResponseSerializer,
            423: APIMessageResponseSerializer,
        },
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data["username"]
        password = serializer.validated_data["password"]

        user = User.objects.filter(username=username).first()
        if user is None:
            user = User.objects.filter(email__iexact=username).first()
        if user is None:
            return Response(
                {"success": False, "data": None, "message": "Invalid credentials."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        if user.is_locked():
            return Response(
                {
                    "success": False,
                    "data": None,
                    "message": "Account is temporarily locked. Please try again later.",
                },
                status=status.HTTP_423_LOCKED,
            )

        if not user.is_active:
            return Response(
                {"success": False, "data": None, "message": "Invalid credentials."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        if not user.check_password(password):
            user.increment_failed_attempts()
            AuditLogService.log(
                user=user,
                action="LOGIN_FAILED",
                details={
                    "username": username,
                    "ip": self._get_client_ip(request),
                },
            )
            return Response(
                {"success": False, "data": None, "message": "Invalid credentials."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        if not user.email_verified:
            return Response(
                {
                    "success": False,
                    "data": None,
                    "message": "Verify your email address before logging in.",
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        user.reset_failed_attempts()
        user.last_login_ip = self._get_client_ip(request)
        user.save(update_fields=["last_login_ip"])

        login(
            request._request,
            user,
            backend="django.contrib.auth.backends.ModelBackend",
        )
        rotate_token(request._request)
        csrf_token = get_token(request._request)
        tokens = get_tokens_for_user(user)

        AuditLogService.log(
            user=user,
            action="LOGIN",
            details={"ip": self._get_client_ip(request)},
        )

        return Response(
            {
                "success": True,
                "data": {
                    "user": UserSerializer(user).data,
                    "tokens": tokens,
                    "csrf_token": csrf_token,
                },
                "message": "Login successful.",
            },
            status=status.HTTP_200_OK,
        )

    def _get_client_ip(self, request):
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            return x_forwarded_for.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR")


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = LogoutRequestSerializer

    @extend_schema(
        request=LogoutRequestSerializer,
        responses={
            200: APIMessageResponseSerializer,
            400: APIMessageResponseSerializer,
        },
    )
    def post(self, request):
        refresh_token = request.data.get("refresh")
        if refresh_token:
            try:
                RefreshToken(refresh_token).blacklist()
            except TokenError:
                return Response(
                    {
                        "success": False,
                        "data": None,
                        "message": "Invalid or expired refresh token.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

        AuditLogService.log(
            user=request.user,
            action="LOGOUT",
            details={"ip": request.META.get("REMOTE_ADDR")},
        )
        return Response(
            {
                "success": True,
                "data": None,
                "message": "Logout successful. Submit the refresh token to revoke it.",
            },
            status=status.HTTP_200_OK,
        )


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        request=ChangePasswordSerializer,
        responses={
            200: APIMessageResponseSerializer,
            400: APIMessageResponseSerializer,
        },
    )
    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)

        user = request.user
        user.set_password(serializer.validated_data["new_password"])
        user.must_change_password = False
        user.save(update_fields=["password", "must_change_password"])

        AuditLogService.log(
            user=request.user,
            action="CHANGE_PASSWORD",
            details={},
        )
        return Response(
            {
                "success": True,
                "data": None,
                "message": "Password changed successfully.",
            },
            status=status.HTTP_200_OK,
        )


class UserListView(generics.ListCreateAPIView):
    required_roles = ["Administrator"]
    permission_classes = [HasRavandRole]
    queryset = User.objects.all()
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ["is_active"]
    search_fields = ["username", "email", "first_name", "last_name"]
    ordering_fields = ["date_joined", "username", "last_login"]
    ordering = ["-date_joined"]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return AdminUserCreateSerializer
        return AdminUserSerializer

    def list(self, request, *args, **kwargs):
        AuditLogService.log(
            user=request.user,
            action="VIEW_USERS",
            resource_type="user",
            details={},
            request=request,
        )
        return super().list(request, *args, **kwargs)

    def perform_create(self, serializer):
        user = serializer.save()
        if not user.email_verified:
            send_verification_email(user)
        AuditLogService.log(
            user=self.request.user,
            action="CREATE_USER",
            resource_type="user",
            resource_id=user.id,
            details={"username": user.username},
            request=self.request,
        )


class UserDetailView(generics.RetrieveUpdateDestroyAPIView):
    required_roles = ["Administrator"]
    permission_classes = [HasRavandRole]
    serializer_class = AdminUserSerializer
    queryset = User.objects.all()

    def get_object(self):
        from django.http import Http404
        user = super().get_object()
        if user.is_superuser or user.groups.filter(name="Ravand | Director").exists():
            raise Http404
        return user

    def perform_update(self, serializer):
        previous_email = serializer.instance.email
        user = serializer.save()
        if user.email != previous_email and not user.email_verified:
            send_verification_email(user)
        AuditLogService.log(
            user=self.request.user,
            action="UPDATE_USER",
            resource_type="user",
            resource_id=user.id,
            details={"username": user.username},
            request=self.request,
        )

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save(update_fields=["is_active"])
        AuditLogService.log(
            user=self.request.user,
            action="DEACTIVATE_USER",
            resource_type="user",
            resource_id=instance.id,
            details={"username": instance.username},
            request=self.request,
        )
