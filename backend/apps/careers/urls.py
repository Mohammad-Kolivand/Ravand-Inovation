from django.urls import path

from . import views


urlpatterns = [
    path("privacy-notice-version/", views.RecruitmentPrivacyNoticeVersionView.as_view(), name="recruitment-privacy-notice-version"),
    path("jobs/", views.JobListView.as_view(), name="career-job-list"),
    path("jobs/<slug:slug>/", views.JobDetailView.as_view(), name="career-job-detail"),
    path("jobs/<slug:slug>/apply/", views.JobApplyView.as_view(), name="career-job-apply"),
    path("my-applications/", views.MyApplicationsView.as_view(), name="my-applications"),
    path("admin/dashboard/", views.AdminDashboardView.as_view(), name="career-admin-dashboard"),
    path("admin/jobs/", views.AdminJobListCreateView.as_view(), name="career-admin-job-list"),
    path("admin/jobs/<slug:slug>/", views.AdminJobDetailView.as_view(), name="career-admin-job-detail"),
    path("admin/applications/", views.AdminApplicationListView.as_view(), name="career-admin-applications"),
    path("admin/applications/<uuid:pk>/", views.AdminApplicationDetailView.as_view(), name="career-admin-application-detail"),
    path("admin/applications/<uuid:pk>/resume/", views.AdminResumeDownloadView.as_view(), name="career-admin-resume-download"),
]
