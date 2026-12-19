from django.contrib.auth import logout
from django.middleware.csrf import get_token, rotate_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie

from drf_spectacular.utils import extend_schema
from rest_framework import permissions, serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit_logs.services import AuditLogService


class CSRFTokenResponseSerializer(serializers.Serializer):
    success = serializers.BooleanField()
    csrf_token = serializers.CharField()


class SessionLogoutResponseSerializer(serializers.Serializer):
    success = serializers.BooleanField()
    message = serializers.CharField()


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CSRFTokenView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    @extend_schema(responses=CSRFTokenResponseSerializer)
    def get(self, request):
        return Response({
            "success": True,
            "csrf_token": get_token(request),
        })


class SessionLogoutView(APIView):
    serializer_class = SessionLogoutResponseSerializer
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(responses=SessionLogoutResponseSerializer)
    def post(self, request):
        AuditLogService.log(
            user=request.user,
            action="LOGOUT",
            details={"method": "session"},
            request=request._request,
        )
        logout(request._request)
        rotate_token(request._request)
        return Response({
            "success": True,
            "message": "Logout successful.",
        })
