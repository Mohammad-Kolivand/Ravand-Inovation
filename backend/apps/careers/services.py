import logging

from django.conf import settings
from django.core.exceptions import ValidationError


logger = logging.getLogger(__name__)


def scan_resume(uploaded_file):
    """Fail closed when malware scanning is enabled but unavailable."""
    if not settings.RESUME_VIRUS_SCAN_ENABLED:
        return "pending"

    try:
        import clamd

        scanner = clamd.ClamdNetworkSocket(
            host=settings.CLAMAV_HOST,
            port=settings.CLAMAV_PORT,
            timeout=settings.CLAMAV_TIMEOUT,
        )
        uploaded_file.seek(0)
        result = scanner.instream(uploaded_file)
        uploaded_file.seek(0)
    except Exception as exc:
        logger.exception("Resume malware scan service is unavailable.")
        raise ValidationError(
            "Resume scanning is temporarily unavailable. Please try again later."
        ) from exc

    status, detail = result.get("stream", (None, None))
    if status == "OK":
        return "clean"
    if status == "FOUND":
        logger.warning("Rejected a resume flagged by malware scanner: %s", detail)
        raise ValidationError("The uploaded PDF failed the security scan.")

    raise ValidationError("The uploaded PDF could not pass the security scan.")
