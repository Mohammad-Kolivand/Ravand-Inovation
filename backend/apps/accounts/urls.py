from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView, TokenVerifyView

from . import views
from .email_verification import (
    PasswordResetConfirmView,
    PasswordResetRequestView,
    ResendVerificationEmailView,
    VerifyEmailView,
)
from .session_views import CSRFTokenView, SessionLogoutView

urlpatterns = [
    path('register/', views.RegisterView.as_view(), name='register'),
    path('email/verify/', VerifyEmailView.as_view(), name='verify-email'),
    path('email/resend-verification/', ResendVerificationEmailView.as_view(), name='resend-verification-email'),
    path('password/reset/', PasswordResetRequestView.as_view(), name='password-reset-request'),
    path('password/reset/confirm/', PasswordResetConfirmView.as_view(), name='password-reset-confirm'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('csrf/', CSRFTokenView.as_view(), name='csrf-token'),
    path('logout/', SessionLogoutView.as_view(), name='logout'),
    path('token/logout/', views.LogoutView.as_view(), name='token_logout'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    path('profile/', views.ProfileView.as_view(), name='profile'),
    path('change-password/', views.ChangePasswordView.as_view(), name='change_password'),
    path('users/', views.UserListView.as_view(), name='user_list'),
    path('users/<uuid:pk>/', views.UserDetailView.as_view(), name='user_detail'),
]
