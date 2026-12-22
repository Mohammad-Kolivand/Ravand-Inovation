from django.conf import settings
from drf_spectacular.utils import extend_schema
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, permissions
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from apps.audit_logs.services import AuditLogService
from apps.core.pagination import StandardResultsPagination
from apps.core.permissions import HasRavandRole
from .models import ContactMessage
from .serializers import AdminContactMessageSerializer, ContactMessageCreateSerializer, ConsultationCreateSerializer, ContactPrivacyNoticeVersionSerializer


class ContactPrivacyNoticeVersionView(APIView):
    serializer_class = ContactPrivacyNoticeVersionSerializer
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    @extend_schema(responses=ContactPrivacyNoticeVersionSerializer)
    def get(self, request):
        return Response({"version": settings.CONTACT_PRIVACY_NOTICE_VERSION})


class ContactMessageCreateView(generics.CreateAPIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []
    serializer_class = ContactMessageCreateSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "contact_submit"

    def perform_create(self, serializer):
        message = serializer.save()
        user = self.request.user if self.request.user.is_authenticated else None
        AuditLogService.log(user=user, action="SUBMIT_CONTACT_MESSAGE", resource_type="contact_message", resource_id=message.id, details={}, request=self.request)


class ConsultationCreateView(generics.CreateAPIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []
    serializer_class = ConsultationCreateSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "contact_submit"

    def perform_create(self, serializer):
        message = serializer.save()
        user = self.request.user if self.request.user.is_authenticated else None
        AuditLogService.log(user=user, action="SUBMIT_CONSULTATION_REQUEST", resource_type="consultation", resource_id=message.id, details={"activity_domain": message.activity_domain}, request=self.request)


class AdminContactMessageListView(generics.ListAPIView):
    permission_classes = [HasRavandRole]
    required_roles = ["Administrator"]
    serializer_class = AdminContactMessageSerializer
    queryset = ContactMessage.objects.filter(request_type=ContactMessage.RequestType.GENERAL)
    pagination_class = StandardResultsPagination
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["status"]
    search_fields = ["name", "email", "phone_number", "subject", "message"]
    ordering_fields = ["created_at", "status"]
    ordering = ["-created_at"]


class AdminContactMessageDetailView(generics.RetrieveUpdateAPIView):
    permission_classes = [HasRavandRole]
    required_roles = ["Administrator"]
    serializer_class = AdminContactMessageSerializer
    queryset = ContactMessage.objects.filter(request_type=ContactMessage.RequestType.GENERAL)


class HRConsultationListView(generics.ListAPIView):
    permission_classes = [HasRavandRole]
    required_roles = ["HR Manager"]
    serializer_class = AdminContactMessageSerializer
    queryset = ContactMessage.objects.filter(request_type=ContactMessage.RequestType.CONSULTATION)
    pagination_class = StandardResultsPagination
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["status", "activity_domain"]
    search_fields = ["name", "email", "phone_number", "subject", "message"]
    ordering_fields = ["created_at", "status"]
    ordering = ["-created_at"]


class HRConsultationDetailView(generics.RetrieveUpdateAPIView):
    permission_classes = [HasRavandRole]
    required_roles = ["HR Manager"]
    serializer_class = AdminContactMessageSerializer
    queryset = ContactMessage.objects.filter(request_type=ContactMessage.RequestType.CONSULTATION)

    def perform_update(self, serializer):
        instance = serializer.save(updated_by=self.request.user)
        AuditLogService.log(user=self.request.user, action="UPDATE_CONSULTATION_REQUEST", resource_type="consultation", resource_id=instance.id, details={"status": instance.status}, request=self.request)
