from django.urls import path

from . import views


urlpatterns = [
    path("privacy-notice-version/", views.ContactPrivacyNoticeVersionView.as_view(), name="contact-privacy-notice-version"),
    path("messages/", views.ContactMessageCreateView.as_view(), name="contact-message-create"),
    path("admin/messages/", views.AdminContactMessageListView.as_view(), name="contact-admin-list"),
    path("admin/messages/<uuid:pk>/", views.AdminContactMessageDetailView.as_view(), name="contact-admin-detail"),
]
