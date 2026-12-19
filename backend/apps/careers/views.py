import csv
from django.conf import settings
from django.db import IntegrityError
from django.core.mail import send_mail
from django.db.models import Q
from django.http import FileResponse, HttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, permissions, status, serializers
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiTypes
from rest_framework.exceptions import ValidationError
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit_logs.services import AuditLogService
from apps.core.pagination import StandardResultsPagination
from apps.core.permissions import HasRavandRole
from apps.accounts.roles import get_role_group_name

from .models import JobApplication, JobPosting
from .serializers import (
    AdminApplicationSerializer,
    ApplicantApplicationSerializer,
    ApplicationReviewSerializer,
    DashboardSummarySerializer,
    RecruitmentPrivacyNoticeVersionSerializer,
    ErrorDetailSerializer,
    JobApplicationCreateSerializer,
    JobPostingSerializer,
    PublicJobPostingSerializer,
)


CAREERS_ROLES = ["Administrator", "HR Manager"]


class RecruitmentPrivacyNoticeVersionView(APIView):
    serializer_class = RecruitmentPrivacyNoticeVersionSerializer
    permission_classes = [permissions.AllowAny]

    @extend_schema(responses=RecruitmentPrivacyNoticeVersionSerializer)
    def get(self, request):
        return Response({"version": settings.RECRUITMENT_PRIVACY_NOTICE_VERSION})


class JobListView(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = PublicJobPostingSerializer
    pagination_class = StandardResultsPagination
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["employment_type", "department", "location"]
    search_fields = ["title", "department", "location", "description"]
    ordering_fields = ["published_at", "title"]
    ordering = ["-published_at"]

    def get_queryset(self):
        now = timezone.now()
        return JobPosting.objects.filter(
            status=JobPosting.Status.PUBLISHED
        ).filter(
            Q(closes_at__isnull=True) | Q(closes_at__gte=now)
        )


class JobDetailView(generics.RetrieveAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = PublicJobPostingSerializer
    lookup_field = "slug"

    def get_queryset(self):
        now = timezone.now()
        return JobPosting.objects.filter(
            status=JobPosting.Status.PUBLISHED
        ).filter(Q(closes_at__isnull=True) | Q(closes_at__gte=now))


class JobApplyView(generics.CreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "job_application"

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        self.job = self.get_job()
        if JobApplication.objects.filter(job=self.job, applicant=request.user).exists():
            raise ValidationError(
                {"job": "You have already applied for this position."}
            )

    serializer_class = JobApplicationCreateSerializer

    def get_job(self):
        now = timezone.now()
        return get_object_or_404(
            JobPosting.objects.filter(status=JobPosting.Status.PUBLISHED).filter(
                Q(closes_at__isnull=True) | Q(closes_at__gte=now)
            ),
            slug=self.kwargs["slug"],
        )

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["job"] = getattr(self, "job", None) or self.get_job()
        return context

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            application = serializer.save()
        except IntegrityError:
            return Response(
                {"detail": "You have already applied for this position."},
                status=status.HTTP_409_CONFLICT,
            )
        AuditLogService.log(
            user=request.user,
            action="SUBMIT_JOB_APPLICATION",
            resource_type="job_application",
            resource_id=application.id,
            details={"job_id": str(application.job_id)},
            request=request,
        )
        return Response(
            ApplicantApplicationSerializer(application).data,
            status=status.HTTP_201_CREATED,
        )


class MyApplicationsView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ApplicantApplicationSerializer
    pagination_class = StandardResultsPagination

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return JobApplication.objects.none()
        return JobApplication.objects.filter(
            applicant=self.request.user
        ).select_related("job")


class AdminJobListCreateView(generics.ListCreateAPIView):
    permission_classes = [HasRavandRole]
    required_roles = CAREERS_ROLES
    serializer_class = JobPostingSerializer
    queryset = JobPosting.objects.all()
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["status", "employment_type", "department"]
    search_fields = ["title", "department", "location"]
    ordering_fields = ["created_at", "published_at", "closes_at", "title"]
    ordering = ["-created_at"]
    pagination_class = StandardResultsPagination

    def perform_create(self, serializer):
        job = serializer.save(created_by=self.request.user)
        AuditLogService.log(
            user=self.request.user,
            action="CREATE_JOB_POSTING",
            resource_type="job_posting",
            resource_id=job.id,
            details={"title": job.title},
            request=self.request,
        )


class AdminJobDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [HasRavandRole]
    required_roles = CAREERS_ROLES
    serializer_class = JobPostingSerializer
    queryset = JobPosting.objects.all()
    lookup_field = "slug"

    def perform_update(self, serializer):
        job = serializer.save(updated_by=self.request.user)
        AuditLogService.log(
            user=self.request.user,
            action="UPDATE_JOB_POSTING",
            resource_type="job_posting",
            resource_id=job.id,
            details={"title": job.title, "status": job.status},
            request=self.request,
        )

    def perform_destroy(self, instance):
        instance.status = JobPosting.Status.ARCHIVED
        instance.save(update_fields=["status", "updated_at"])
        AuditLogService.log(
            user=self.request.user,
            action="ARCHIVE_JOB_POSTING",
            resource_type="job_posting",
            resource_id=instance.id,
            details={"title": instance.title},
            request=self.request,
        )


class AdminApplicationListView(generics.ListAPIView):
    permission_classes = [HasRavandRole]
    required_roles = CAREERS_ROLES
    serializer_class = AdminApplicationSerializer
    queryset = JobApplication.objects.select_related(
        "job", "applicant", "reviewed_by"
    )
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["status", "scan_status", "job"]
    search_fields = ["full_name", "email", "phone_number", "job__title"]
    ordering_fields = ["submitted_at", "reviewed_at", "status"]
    ordering = ["-submitted_at"]
    pagination_class = StandardResultsPagination

    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        AuditLogService.log(
            user=request.user,
            action="VIEW_JOB_APPLICATIONS",
            resource_type="job_application",
            details={},
            request=request,
        )
        return response


class AdminApplicationDetailView(generics.RetrieveUpdateAPIView):
    permission_classes = [HasRavandRole]
    required_roles = CAREERS_ROLES
    queryset = JobApplication.objects.select_related(
        "job", "applicant", "reviewed_by"
    )

    def get_serializer_class(self):
        if self.request.method in ["PUT", "PATCH"]:
            return ApplicationReviewSerializer
        return AdminApplicationSerializer

    def retrieve(self, request, *args, **kwargs):
        response = super().retrieve(request, *args, **kwargs)
        AuditLogService.log(
            user=request.user,
            action="VIEW_JOB_APPLICATION",
            resource_type="job_application",
            resource_id=kwargs.get("pk", ""),
            details={},
            request=request,
        )
        return response

    def perform_update(self, serializer):
        previous_status = serializer.instance.status
        application = serializer.save()
        if application.status != previous_status:
            send_application_status_email(application)
        AuditLogService.log(
            user=self.request.user,
            action="REVIEW_JOB_APPLICATION",
            resource_type="job_application",
            resource_id=application.id,
            details={"status": application.status},
            request=self.request,
        )


class AdminResumeDownloadView(APIView):
    serializer_class = ErrorDetailSerializer
    permission_classes = [HasRavandRole]
    required_roles = CAREERS_ROLES

    @extend_schema(
        responses={
            200: OpenApiResponse(response=OpenApiTypes.BINARY, description="PDF resume download"),
            404: ErrorDetailSerializer,
            409: ErrorDetailSerializer,
        }
    )
    def get_application(self, request, pk):
        return get_object_or_404(
            JobApplication.objects.select_related("job"), pk=pk
        )

    def get(self, request, pk):
        application = self.get_application(request, pk)
        if application.scan_status != JobApplication.ScanStatus.CLEAN:
            return Response(
                {"detail": "The resume is not available until its security scan is clean."},
                status=status.HTTP_409_CONFLICT,
            )
        if not application.resume:
            return Response(
                {"detail": "Resume file not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        try:
            file_handle = application.resume.open("rb")
        except OSError:
            return Response(
                {"detail": "Resume file not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        AuditLogService.log(
            user=request.user,
            action="DOWNLOAD_JOB_RESUME",
            resource_type="job_application",
            resource_id=application.id,
            details={"job_id": str(application.job_id)},
            request=request,
        )
        response = FileResponse(
            file_handle,
            as_attachment=True,
            filename=f"resume-{application.id}.pdf",
            content_type="application/pdf",
        )
        response["X-Content-Type-Options"] = "nosniff"
        response["Cache-Control"] = "private, no-store, max-age=0"
        response["Pragma"] = "no-cache"
        return response


class AdminDashboardView(APIView):
    serializer_class = DashboardSummarySerializer
    permission_classes = [HasRavandRole]
    required_roles = CAREERS_ROLES

    @extend_schema(responses=DashboardSummarySerializer)
    def get(self, request):
        AuditLogService.log(
            user=request.user,
            action="VIEW_HR_DASHBOARD",
            resource_type="careers_dashboard",
            details={},
            request=request,
        )
        now = timezone.now()
        jobs = JobPosting.objects.all()
        applications = JobApplication.objects.all()
        data = {
            "open_jobs": jobs.filter(status=JobPosting.Status.PUBLISHED).filter(
                Q(closes_at__isnull=True) | Q(closes_at__gte=now)
            ).count(),
            "total_jobs": jobs.count(),
            "total_applications": applications.count(),
            "pending_scan": applications.filter(
                scan_status=JobApplication.ScanStatus.PENDING
            ).count(),
            "submitted": applications.filter(
                status=JobApplication.Status.SUBMITTED
            ).count(),
            "reviewing": applications.filter(
                status=JobApplication.Status.REVIEWING
            ).count(),
            "shortlisted": applications.filter(
                status=JobApplication.Status.SHORTLISTED
            ).count(),
        }
        return Response(DashboardSummarySerializer(data).data)



def csv_safe(value):
    if isinstance(value, str) and value.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + value
    return value


def send_application_status_email(application):
    recipient = application.email or application.applicant.email
    if not recipient:
        return
    send_mail(
        subject=f"Update on your application: {application.job.title}",
        message=(
            f"The status of your application for {application.job.title} "
            f"has changed to: {application.get_status_display()}.\n\n"
            "Sign in to your Ravand account to view your application status."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[recipient],
        fail_silently=True,
    )


class ApplicantApplicationDetailView(generics.RetrieveAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ApplicantApplicationSerializer

    def get_queryset(self):
        return JobApplication.objects.filter(
            applicant=self.request.user
        ).select_related("job")


class EmployerJobListCreateView(generics.ListCreateAPIView):
    permission_classes = [HasRavandRole]
    required_roles = ["Administrator", "Employer"]
    serializer_class = JobPostingSerializer
    pagination_class = StandardResultsPagination

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return JobPosting.objects.none()
        queryset = JobPosting.objects.all()
        if self.request.user.is_superuser or self.request.user.groups.filter(
            name=get_role_group_name("Administrator")
        ).exists():
            return queryset
        return queryset.filter(created_by=self.request.user)

    def perform_create(self, serializer):
        job = serializer.save(created_by=self.request.user)
        AuditLogService.log(
            user=self.request.user,
            action="EMPLOYER_CREATE_JOB",
            resource_type="job_posting",
            resource_id=job.id,
            details={"title": job.title},
            request=self.request,
        )


class EmployerJobDetailView(generics.RetrieveUpdateDestroyAPIView):
    lookup_field = "slug"
    permission_classes = [HasRavandRole]
    required_roles = ["Administrator", "Employer"]
    serializer_class = JobPostingSerializer

    def get_queryset(self):
        queryset = JobPosting.objects.all()
        if self.request.user.is_superuser or self.request.user.groups.filter(
            name=get_role_group_name("Administrator")
        ).exists():
            return queryset
        return queryset.filter(created_by=self.request.user)

    def perform_update(self, serializer):
        job = serializer.save(updated_by=self.request.user)
        AuditLogService.log(
            user=self.request.user,
            action="EMPLOYER_UPDATE_JOB",
            resource_type="job_posting",
            resource_id=job.id,
            details={"title": job.title},
            request=self.request,
        )

    def perform_destroy(self, instance):
        instance.status = JobPosting.Status.ARCHIVED
        instance.save(update_fields=["status", "updated_at"])
        AuditLogService.log(
            user=self.request.user,
            action="EMPLOYER_ARCHIVE_JOB",
            resource_type="job_posting",
            resource_id=instance.id,
            details={"title": instance.title},
            request=self.request,
        )


class EmployerApplicationListView(generics.ListAPIView):
    permission_classes = [HasRavandRole]
    required_roles = ["Administrator", "Employer"]
    serializer_class = AdminApplicationSerializer
    pagination_class = StandardResultsPagination
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["status", "scan_status", "job"]
    search_fields = ["full_name", "email", "job__title"]
    ordering_fields = ["submitted_at", "reviewed_at", "status"]
    ordering = ["-submitted_at"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return JobApplication.objects.none()
        queryset = JobApplication.objects.select_related(
            "job", "applicant", "reviewed_by"
        )
        if self.request.user.is_superuser or self.request.user.groups.filter(
            name=get_role_group_name("Administrator")
        ).exists():
            return queryset
        return queryset.filter(job__created_by=self.request.user)


class EmployerApplicationDetailView(AdminApplicationDetailView):
    permission_classes = [HasRavandRole]
    required_roles = ["Administrator", "Employer"]

    def get_queryset(self):
        queryset = JobApplication.objects.select_related(
            "job", "applicant", "reviewed_by"
        )
        if self.request.user.is_superuser or self.request.user.groups.filter(
            name=get_role_group_name("Administrator")
        ).exists():
            return queryset
        return queryset.filter(job__created_by=self.request.user)


class EmployerResumeDownloadView(AdminResumeDownloadView):
    permission_classes = [HasRavandRole]
    required_roles = ["Administrator", "Employer"]

    def get_application(self, request, pk):
        queryset = JobApplication.objects.select_related("job")
        is_admin = request.user.is_superuser or request.user.groups.filter(
            name=get_role_group_name("Administrator")
        ).exists()
        if not is_admin:
            queryset = queryset.filter(job__created_by=request.user)
        return get_object_or_404(queryset, pk=pk)


class EmployerDashboardSerializer(serializers.Serializer):
    jobs = serializers.IntegerField()
    open_jobs = serializers.IntegerField()
    applications = serializers.IntegerField()
    submitted = serializers.IntegerField()
    reviewing = serializers.IntegerField()
    shortlisted = serializers.IntegerField()


class EmployerDashboardView(APIView):
    serializer_class = EmployerDashboardSerializer
    permission_classes = [HasRavandRole]
    required_roles = ["Administrator", "Employer"]

    @extend_schema(responses=EmployerDashboardSerializer)
    def get(self, request):
        jobs = JobPosting.objects.all()
        applications = JobApplication.objects.all()
        if not request.user.is_superuser and not request.user.groups.filter(
            name=get_role_group_name("Administrator")
        ).exists():
            jobs = jobs.filter(created_by=request.user)
            applications = applications.filter(job__created_by=request.user)
        data = {
            "jobs": jobs.count(),
            "open_jobs": jobs.filter(status=JobPosting.Status.PUBLISHED).filter(
                Q(closes_at__isnull=True) | Q(closes_at__gte=timezone.now())
            ).count(),
            "applications": applications.count(),
            "submitted": applications.filter(
                status=JobApplication.Status.SUBMITTED
            ).count(),
            "reviewing": applications.filter(
                status=JobApplication.Status.REVIEWING
            ).count(),
            "shortlisted": applications.filter(
                status=JobApplication.Status.SHORTLISTED
            ).count(),
        }
        return Response(data)



class AdminApplicationExportView(APIView):
    serializer_class = ErrorDetailSerializer
    permission_classes = [HasRavandRole]
    required_roles = CAREERS_ROLES

    @extend_schema(
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.BINARY,
                description="CSV export of recruitment applications",
            )
        }
    )
    def get(self, request):
        applications = JobApplication.objects.select_related(
            "job", "applicant", "reviewed_by"
        ).order_by("-submitted_at")
        status_filter = request.query_params.get("status")
        job_filter = request.query_params.get("job")
        if status_filter:
            applications = applications.filter(status=status_filter)
        if job_filter:
            applications = applications.filter(job_id=job_filter)

        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = 'attachment; filename="ravand-applications.csv"'
        response["Cache-Control"] = "private, no-store, max-age=0"
        response.write("\ufeff")
        writer = csv.writer(response)
        writer.writerow([
            "Application ID",
            "Job",
            "Applicant",
            "Email",
            "Phone",
            "Status",
            "Scan Status",
            "Submitted At",
            "Reviewed At",
        ])
        for application in applications.iterator(chunk_size=500):
            writer.writerow([
                application.pk,
                csv_safe(application.job.title),
                csv_safe(application.full_name),
                csv_safe(application.email or application.applicant.email),
                csv_safe(application.phone_number),
                application.get_status_display(),
                application.get_scan_status_display(),
                application.submitted_at.isoformat(),
                application.reviewed_at.isoformat() if application.reviewed_at else "",
            ])

        AuditLogService.log(
            user=request.user,
            action="EXPORT_JOB_APPLICATIONS",
            resource_type="job_application",
            details={"status": status_filter, "job": job_filter},
            request=request,
        )
        return response
