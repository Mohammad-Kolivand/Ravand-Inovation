from django.conf import settings
from django.conf.urls.static import static
from django.http import JsonResponse
from django.db import DatabaseError, connection
from rest_framework import permissions
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView


def health_check(request):
    return JsonResponse({"status": "ok", "service": "ravand-api"})


def readiness_check(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except DatabaseError:
        return JsonResponse(
            {
                "status": "error",
                "service": "ravand-api",
                "checks": {"database": "unavailable"},
            },
            status=503,
        )

    return JsonResponse(
        {
            "status": "ok",
            "service": "ravand-api",
            "checks": {"database": "ok"},
        }
    )


urlpatterns = [
    path("health/live/", health_check, name="health-live"),
    path("health/", readiness_check, name="health-ready"),
    path("api/schema/", SpectacularAPIView.as_view(permission_classes=[permissions.AllowAny]), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema", permission_classes=[permissions.AllowAny]),
        name="swagger-ui",
    ),
    path("api/v1/", include("apps.core.urls")),
    path("api/v1/tags/", include("apps.tags.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
