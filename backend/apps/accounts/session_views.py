from django.contrib.auth import logout
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie

from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit_logs.services import AuditLogService


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CSRFTokenView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def get(self, request):
        return Response({
            "success": True,
            "csrf_token": get_token(request),
        })


class SessionLogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        AuditLogService.log(
            user=request.user,
            action="LOGOUT",
            details={"method": "session"},
            request=request._request,
        )
        logout(request._request)
        return Response({
            "success": True,
            "message": "Logout successful.",
        })
