import io
import json
from unittest import mock

from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image

from jobs.models import Application, Company, Round
from jobs.services.providers.base import AITimeout

from .base import JobsTestCase
from .test_extraction import REPLY, mock_provider


def image_file(name="shot.png", image_format="PNG", extra_bytes=0):
    buffer = io.BytesIO()
    Image.new("RGB", (20, 20), "white").save(buffer, image_format)
    return SimpleUploadedFile(name, buffer.getvalue() + b"\0" * extra_bytes, "image/png")


class ExtractApiTests(JobsTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()  # Extract requests are counted in the cache.
        patcher = mock_provider(json.dumps(REPLY))
        self.provider = patcher.start().return_value
        self.addCleanup(patcher.stop)

    def extract(self, **data):
        return self.client.post("/api/extract", data, format="multipart")

    def sent(self):
        return self.provider.generate_json.call_args.kwargs

    def test_text_returns_suggestions_and_saves_nothing(self):
        response = self.extract(text="Acme is hiring")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["company"], "Acme")
        self.assertEqual(response.data["rounds"][0]["name"], "HR")
        self.assertIsNone(self.sent()["image"])
        for model in [Application, Company, Round]:
            self.assertFalse(model.objects.exists())

    def test_image_type_comes_from_the_file_itself(self):
        for image_format, mime in [
            ("PNG", "image/png"),
            ("JPEG", "image/jpeg"),
            ("WEBP", "image/webp"),
        ]:
            with self.subTest(image_format=image_format):
                file = image_file("wrong-name.txt", image_format)
                content = file.read()
                file.seek(0)
                self.assertEqual(self.extract(image=file).status_code, 200)
                self.assertEqual(self.sent()["image_mime"], mime)
                self.assertEqual(self.sent()["image"], content)

    def test_large_image_is_never_written_to_disk(self):
        with mock.patch("tempfile.NamedTemporaryFile", side_effect=AssertionError):
            response = self.extract(image=image_file(extra_bytes=4 * 1024 * 1024))
        self.assertEqual(response.status_code, 200)

    def test_bad_requests(self):
        megabyte = 1024 * 1024
        for name, data, field in [
            ("empty", {}, "non_field_errors"),
            ("only spaces", {"text": "   "}, "non_field_errors"),
            ("text too long", {"text": "x" * 20_001}, "text"),
            ("image over 5 MB", {"image": image_file(extra_bytes=5 * megabyte)}, "image"),
            ("image far over 5 MB", {"image": image_file(extra_bytes=8 * megabyte)}, "image"),
            ("text as png", {"image": SimpleUploadedFile("a.png", b"hi", "image/png")}, "image"),
            ("gif as png", {"image": image_file("a.png", "GIF")}, "image"),
        ]:
            with self.subTest(name):
                response = self.extract(**data)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(set(response.data), {field})
        self.provider.generate_json.assert_not_called()

    def test_provider_timeout(self):
        self.provider.generate_json.side_effect = AITimeout()
        response = self.extract(text="post")
        self.assertEqual(response.status_code, 504)
        self.assertIn("too long", response.data["detail"])

    def test_malformed_reply(self):
        self.provider.generate_json.return_value = "Sure! Here is the JSON"
        response = self.extract(text="post")
        self.assertEqual(response.status_code, 502)
        self.assertIn("unreadable", response.data["detail"])

    def test_rate_limit_is_per_user(self):
        for _ in range(20):
            self.assertEqual(self.extract(text="post").status_code, 200)
        response = self.extract(text="post")
        self.assertEqual(response.status_code, 429)
        self.assertIn("hourly extraction limit", response.data["detail"])

        self.client.force_authenticate(self.other_user)
        self.assertEqual(self.extract(text="post").status_code, 200)

    def test_login_is_required(self):
        self.client = self.client_class()
        self.assertEqual(self.extract(text="post").status_code, 401)


class MissingKeyTests(JobsTestCase):
    @override_settings(AI_API_KEY="")
    def test_missing_api_key(self):
        cache.clear()
        response = self.client.post("/api/extract", {"text": "post"}, format="multipart")
        self.assertEqual(response.status_code, 503)
        self.assertIn("AI_API_KEY", response.data["detail"])
