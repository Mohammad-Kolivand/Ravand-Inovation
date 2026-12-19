from django.conf import settings
from django.core.files.storage import FileSystemStorage, Storage
from django.utils.deconstruct import deconstructible


@deconstructible
class PrivateResumeStorage(Storage):
    """Private resume storage with no public URL."""

    def __init__(self):
        super().__init__()
        if settings.USE_S3_STORAGE:
            from storages.backends.s3boto3 import S3Boto3Storage

            self._storage = S3Boto3Storage(
                bucket_name=settings.AWS_PRIVATE_RESUME_BUCKET_NAME,
                location="resumes",
                default_acl=None,
                querystring_auth=True,
                file_overwrite=False,
                custom_domain=None,
            )
        else:
            self._storage = FileSystemStorage(
                location=settings.PRIVATE_MEDIA_ROOT,
                base_url="/private-files-not-served/",
            )

    def _open(self, name, mode="rb"):
        return self._storage.open(name, mode)

    def _save(self, name, content):
        return self._storage.save(name, content)

    def delete(self, name):
        return self._storage.delete(name)

    def exists(self, name):
        return self._storage.exists(name)

    def size(self, name):
        return self._storage.size(name)

    def listdir(self, path):
        return self._storage.listdir(path)

    def get_valid_name(self, name):
        return self._storage.get_valid_name(name)

    def get_available_name(self, name, max_length=None):
        return self._storage.get_available_name(name, max_length=max_length)

    def path(self, name):
        if settings.USE_S3_STORAGE:
            raise NotImplementedError("Object storage does not expose local paths.")
        return self._storage.path(name)

    def url(self, name):
        raise ValueError("Private resume files do not have public URLs.")


private_resume_storage = PrivateResumeStorage()
