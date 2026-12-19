import logging
from abc import ABC, abstractmethod

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured


logger = logging.getLogger(__name__)


class SMSProvider(ABC):
    @abstractmethod
    def send(self, phone_number, message):
        raise NotImplementedError


class DisabledSMSProvider(SMSProvider):
    def send(self, phone_number, message):
        raise ImproperlyConfigured(
            "SMS delivery is not configured. Set OTP_SMS_PROVIDER after "
            "choosing an SMS gateway for Ravand."
        )


class ConsoleSMSProvider(SMSProvider):
    def send(self, phone_number, message):
        if not settings.DEBUG:
            raise ImproperlyConfigured(
                "Console SMS provider cannot be used in production."
            )

        logger.info(
            "Development SMS for %s: %s",
            phone_number,
            message,
        )
        return True


def get_sms_provider():
    provider_path = getattr(settings, "OTP_SMS_PROVIDER", "").strip()

    if not provider_path:
        return DisabledSMSProvider()

    from django.utils.module_loading import import_string

    provider_class = import_string(provider_path)
    return provider_class()
