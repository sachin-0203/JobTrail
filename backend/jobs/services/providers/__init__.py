from django.conf import settings
from django.utils.module_loading import import_string

from .base import AINotConfigured

# To add a provider, write a Provider subclass and list it here.
PROVIDERS = {
    "gemini": "jobs.services.providers.gemini.GeminiProvider",
}


def get_provider():
    if not settings.AI_API_KEY:
        raise AINotConfigured("Extraction is not set up: AI_API_KEY is missing on the server.")
    if not settings.AI_MODEL:
        raise AINotConfigured("Extraction is not set up: AI_MODEL is missing on the server.")
    if settings.AI_PROVIDER not in PROVIDERS:
        raise AINotConfigured(
            f"Extraction is not set up: AI_PROVIDER must be one of {', '.join(PROVIDERS)}."
        )
    # Imported only when used, so other providers do not need this one's SDK.
    provider_class = import_string(PROVIDERS[settings.AI_PROVIDER])
    return provider_class(settings.AI_API_KEY, settings.AI_MODEL, settings.AI_TIMEOUT_SECONDS)
