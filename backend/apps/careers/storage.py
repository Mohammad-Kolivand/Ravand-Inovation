from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.utils.deconstruct import deconstructible


@deconstructible
class PrivateResumeStorage(FileSystemStorage):
    """Filesystem storage with no public URL for confidential resumes."""

    def __init__(self):
        super().__init__(
            location=settings.PRIVATE_MEDIA_ROOT,
            base_url="/private-files-not-served/",
        )

    def url(self, name):
        raise ValueError("Private resume files do not have public URLs.")


private_resume_storage = PrivateResumeStorage()
