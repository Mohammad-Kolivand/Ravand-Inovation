from django.contrib.auth import get_user_model
from django.test import override_settings
from rest_framework.test import APITestCase


User = get_user_model()


class MediaUploadAvailabilityTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_superuser(
            username="media_admin",
            email="media-admin@example.test",
            password="A-strong-admin-password-2026",
        )
        self.client.force_authenticate(self.user)

    @override_settings(MEDIA_UPLOADS_ENABLED=False)
    def test_media_uploads_are_disabled_without_durable_storage(self):
        response = self.client.post("/api/v1/media/", {}, format="multipart")

        self.assertEqual(response.status_code, 503)
        self.assertIn("persistent storage", response.data["detail"])
