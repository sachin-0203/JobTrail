import warnings

from django.core.files.uploadhandler import MemoryFileUploadHandler
from PIL import Image

MAX_IMAGE_BYTES = 5 * 1024 * 1024
MAX_IMAGE_PIXELS = 50_000_000
IMAGE_MIME_TYPES = {"PNG": "image/png", "JPEG": "image/jpeg", "WEBP": "image/webp"}


class InMemoryUploadHandler(MemoryFileUploadHandler):
    """Keeps uploads of any size in memory, so an image is never written to disk.

    The view checks the request size before this handler reads anything.
    """

    def handle_raw_input(self, *args, **kwargs):
        self.activated = True


def get_image_mime(file):
    """Return the real MIME type of an image file, or None if it is not allowed."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(file, formats=list(IMAGE_MIME_TYPES)) as image:
                if image.width * image.height > MAX_IMAGE_PIXELS:
                    return None
                mime = IMAGE_MIME_TYPES[image.format]
                image.verify()
    except Exception:  # Pillow raises many different errors for broken files.
        return None
    finally:
        file.seek(0)
    return mime
