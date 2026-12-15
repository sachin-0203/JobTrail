from rest_framework import status
from rest_framework.exceptions import APIException


class AIError(APIException):
    """The provider failed or sent an unusable reply. DRF turns it into a response."""

    status_code = status.HTTP_502_BAD_GATEWAY
    default_detail = "The AI provider could not process this. Please try again."


class AITimeout(AIError):
    status_code = status.HTTP_504_GATEWAY_TIMEOUT
    default_detail = "The AI provider took too long to answer. Please try again."


class AIBusy(AIError):
    """The model is overloaded or out of quota. Another model may still work."""

    default_detail = "The AI provider is overloaded. Please try again in a moment."


class AINotConfigured(AIError):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    default_detail = "Extraction is not set up on this server."


class Provider:
    """What every AI provider must implement."""

    def __init__(self, api_key, model, timeout):
        self.api_key = api_key
        self.model = model
        self.timeout = timeout  # in seconds

    def generate_json(self, instructions, text, schema, image=None, image_mime=None):
        """Return the model's reply as a string that should contain JSON.

        `instructions` are the trusted rules, kept apart from the untrusted `text`
        and `image`. Raise AIError or AITimeout on failure, without including the
        text or the image in the error or in a log.
        """
        raise NotImplementedError
