from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework import exceptions
from rest_framework_simplejwt.authentication import JWTAuthentication as BaseJWTAuthentication
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()


class JWTAuthentication(BaseJWTAuthentication):
    def authenticate(self, request):
        try:
            result = super().authenticate(request)
            if result is None:
                return None

            user, token = result
            if not user.is_active:
                raise exceptions.AuthenticationFailed("User account is disabled.")
            if user.is_locked():
                raise exceptions.AuthenticationFailed("Account is temporarily locked.")
            return user, token
        except exceptions.AuthenticationFailed:
            raise
        except Exception as exc:
            raise exceptions.AuthenticationFailed("Invalid token.") from exc

    def get_user(self, validated_token):
        try:
            user_id = validated_token.get("user_id")
            if user_id is None:
                raise exceptions.AuthenticationFailed("Invalid token.")
            return User.objects.get(id=user_id)
        except User.DoesNotExist as exc:
            raise exceptions.AuthenticationFailed("User not found.") from exc


def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    access = refresh.access_token
    jwt_settings = settings.SIMPLE_JWT

    return {
        "access": str(access),
        "refresh": str(refresh),
        "access_lifetime": int(jwt_settings["ACCESS_TOKEN_LIFETIME"].total_seconds()),
        "refresh_lifetime": int(jwt_settings["REFRESH_TOKEN_LIFETIME"].total_seconds()),
    }


from rest_framework.authentication import SessionAuthentication


class CSRFEnforcedSessionAuthentication(SessionAuthentication):
    """
    Enforce CSRF validation for OTP endpoints, including anonymous requests.
    """

    def authenticate(self, request):
        self.enforce_csrf(request)

        user = getattr(request._request, "user", None)

        if user and user.is_active:
            return user, None

        return None
