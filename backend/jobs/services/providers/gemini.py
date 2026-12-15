import logging

import httpx2  # The HTTP client used by google-genai.
from google import genai
from google.genai import errors, types

from .base import AIBusy, AIError, AITimeout, Provider

logger = logging.getLogger(__name__)

MESSAGES = {
    401: "The AI provider rejected the API key. Check AI_API_KEY on the server.",
    403: "The AI provider rejected the API key. Check AI_API_KEY on the server.",
    404: "The AI model was not found. Check AI_MODEL on the server.",
}
BUSY_MESSAGES = {
    429: "The AI provider's usage limit is reached. Please try again later.",
    500: "The AI provider had a problem. Please try again in a moment.",
    503: None,  # The default message of AIBusy.
}


class GeminiProvider(Provider):
    def generate_json(self, instructions, text, schema, image=None, image_mime=None):
        parts = [types.Part.from_text(text=text)]
        if image:
            parts.append(types.Part.from_bytes(data=image, mime_type=image_mime))

        # The SDK does not retry by default, so the timeout covers the whole wait.
        client = genai.Client(
            api_key=self.api_key,
            http_options=types.HttpOptions(timeout=int(self.timeout * 1000)),  # milliseconds
        )
        # Errors are raised "from None" so the request never ends up in a traceback.
        try:
            response = client.models.generate_content(
                model=self.model,
                contents=types.Content(role="user", parts=parts),
                config=types.GenerateContentConfig(
                    system_instruction=instructions,
                    response_mime_type="application/json",
                    response_json_schema=schema,
                ),
            )
        except httpx2.TimeoutException:
            raise AITimeout() from None
        except httpx2.HTTPError as error:
            logger.warning("Gemini connection failed: %s", type(error).__name__)
            raise AIError("Could not reach the AI provider. Please try again.") from None
        except errors.APIError as error:
            logger.warning("Gemini request failed: %s %s", error.code, error.status)
            if error.code in (408, 504):
                raise AITimeout() from None
            if error.code in BUSY_MESSAGES:
                raise AIBusy(BUSY_MESSAGES[error.code]) from None
            raise AIError(MESSAGES.get(error.code)) from None

        if not response.text:
            raise AIError("The AI provider returned no answer for this content.")
        return response.text
