import logging

from django.conf import settings
from django.core.exceptions import ValidationError


logger = logging.getLogger(__name__)


def scan_uploaded_file(uploaded_file):
    """Scan an uploaded file and fail closed when the scanner is unavailable."""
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
    except Exception as exc:
        logger.exception("ClamAV is unavailable while scanning an uploaded file.")
        raise ValidationError(
            "File scanning is temporarily unavailable. Please try again later."
        ) from exc
    finally:
        try:
            uploaded_file.seek(0)
        except (AttributeError, OSError):
            pass

    status, detail = result.get("stream", (None, None))
    if status == "OK":
        return "clean"
    if status == "FOUND":
        logger.warning("Rejected an upload flagged by ClamAV: %s", detail)
        raise ValidationError("The uploaded file failed the security scan.")

    raise ValidationError("The uploaded file could not pass the security scan.")


def scan_resume(uploaded_file):
    """Keep the resume-specific service API while sharing the scanner."""
    return scan_uploaded_file(uploaded_file)
