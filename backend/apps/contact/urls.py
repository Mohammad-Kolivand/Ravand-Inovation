from django.urls import path
from . import views

urlpatterns = [
    path("privacy-notice-version/", views.ContactPrivacyNoticeVersionView.as_view(), name="contact-privacy-notice-version"),
    path("messages/", views.ContactMessageCreateView.as_view(), name="contact-message-create"),
    path("consultations/", views.ConsultationCreateView.as_view(), name="consultation-create"),
    path("admin/messages/", views.AdminContactMessageListView.as_view(), name="contact-admin-list"),
    path("admin/messages/<uuid:pk>/", views.AdminContactMessageDetailView.as_view(), name="contact-admin-detail"),
    path("hr/consultations/", views.HRConsultationListView.as_view(), name="hr-consultation-list"),
    path("hr/consultations/<uuid:pk>/", views.HRConsultationDetailView.as_view(), name="hr-consultation-detail"),
]
