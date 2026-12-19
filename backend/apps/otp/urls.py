from django.urls import path

from apps.accounts.otp_views import OTPRequestView, OTPVerifyView

urlpatterns = [
    path("request/", OTPRequestView.as_view(), name="otp-request"),
    path("verify/", OTPVerifyView.as_view(), name="otp-verify"),
]
