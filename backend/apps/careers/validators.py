from pathlib import PurePath

from django.core.exceptions import ValidationError


MAX_RESUME_SIZE = 5 * 1024 * 1024


def validate_resume_pdf(uploaded_file):
    name = PurePath(uploaded_file.name or "").name

    if PurePath(name).suffix.lower() != ".pdf":
        raise ValidationError("Only PDF resumes are accepted.")

    if uploaded_file.size <= 0 or uploaded_file.size > MAX_RESUME_SIZE:
        raise ValidationError("The PDF file must be between 1 byte and 5 MB.")

    original_position = uploaded_file.tell()
    try:
        uploaded_file.seek(0)
        header = uploaded_file.read(1024)
        uploaded_file.seek(max(0, uploaded_file.size - 1024))
        trailer = uploaded_file.read(1024)
    finally:
        uploaded_file.seek(original_position)

    if b"%PDF-" not in header or b"%%EOF" not in trailer:
        raise ValidationError("The uploaded file is not a valid PDF document.")
