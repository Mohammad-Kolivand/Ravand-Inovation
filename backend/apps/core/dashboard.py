from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import permissions, serializers
from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.roles import get_role_group_name
from apps.audit_logs.models import AuditLog
from apps.audit_logs.serializers import AuditLogSerializer
from apps.careers.models import JobApplication, JobPosting
from apps.contact.models import ContactMessage
from apps.core.permissions import HasRavandRole
from apps.equipment.models import Equipment
from apps.licenses.models import License
from apps.media_manager.models import MediaFile
from apps.pages.models import Page
from apps.products.models import Product
from apps.services.models import Service
from apps.software.models import Software
from apps.solutions.models import Solution


User = get_user_model()


class DashboardCountsSerializer(serializers.Serializer):
    users = serializers.IntegerField()
    products = serializers.IntegerField()
    equipment = serializers.IntegerField()
    solutions = serializers.IntegerField()
    licenses = serializers.IntegerField()
    services = serializers.IntegerField()
    software = serializers.IntegerField()
    pages = serializers.IntegerField()
    media_files = serializers.IntegerField()
    open_jobs = serializers.IntegerField()
    total_job_applications = serializers.IntegerField()
    new_contact_messages = serializers.IntegerField()


class DashboardDataSerializer(serializers.Serializer):
    counts = DashboardCountsSerializer()
    recent_activity = AuditLogSerializer(many=True)


class DashboardSummaryResponseSerializer(serializers.Serializer):
    success = serializers.BooleanField()
    data = DashboardDataSerializer()


class DashboardSummaryView(APIView):
    serializer_class = DashboardSummaryResponseSerializer
    permission_classes = [HasRavandRole]
    required_roles = ["Administrator"]

    @extend_schema(responses=DashboardSummaryResponseSerializer)
    def get(self, request):
        now = timezone.now()
        data = {
            "users": User.objects.count(),
            "products": Product.objects.count(),
            "equipment": Equipment.objects.count(),
            "solutions": Solution.objects.count(),
            "licenses": License.objects.count(),
            "services": Service.objects.count(),
            "software": Software.objects.count(),
            "pages": Page.objects.count(),
            "media_files": MediaFile.objects.count(),
            "open_jobs": JobPosting.objects.filter(
                status=JobPosting.Status.PUBLISHED
            ).filter(
                models_q_open(now)
            ).count(),
            "total_job_applications": JobApplication.objects.count(),
            "new_contact_messages": ContactMessage.objects.filter(
                status=ContactMessage.Status.NEW
            ).count(),
        }
        recent_activity = AuditLog.objects.select_related("user").order_by(
            "-created_at"
        )[:10]

        return Response({
            "success": True,
            "data": {
                "counts": data,
                "recent_activity": AuditLogSerializer(
                    recent_activity,
                    many=True,
                ).data,
            },
        })


def models_q_open(now):
    from django.db.models import Q

    return Q(closes_at__isnull=True) | Q(closes_at__gte=now)
