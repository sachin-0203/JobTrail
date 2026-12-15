import json
import logging
import os
import subprocess
import sys

from django.conf import settings
from django.db import IntegrityError
from django.test import SimpleTestCase, TestCase
from django.urls import URLPattern, get_resolver, reverse
from rest_framework.test import APIClient

from config.logs import PrivateFormatter

PUBLIC = {"health", "register", "login", "refresh", "logout"}


def all_patterns(patterns):
    for pattern in patterns:
        if isinstance(pattern, URLPattern):
            yield pattern
        else:
            yield from all_patterns(pattern.url_patterns)


class LoginRequiredTests(TestCase):
    def test_every_endpoint_needs_a_token_unless_listed_as_public(self):
        """Reads the URL list, so a new endpoint is covered without changing this test."""
        checked = 0
        for pattern in all_patterns(get_resolver().url_patterns):
            if pattern.name in PUBLIC:
                continue
            args = [1] if "<int:pk>" in str(pattern.pattern) else []
            url = reverse(pattern.name, args=args)
            for method in ["get", "post", "patch", "delete"]:
                if hasattr(pattern.callback.view_class, method):
                    with self.subTest(method=method, url=url):
                        response = getattr(APIClient(), method)(url)
                        self.assertEqual(response.status_code, 401)
                        checked += 1
        self.assertGreater(checked, 15)


class ProductionSettingsTests(SimpleTestCase):
    NAMES = [
        "SECURE_SSL_REDIRECT",
        "SECURE_HSTS_SECONDS",
        "SECURE_CONTENT_TYPE_NOSNIFF",
        "X_FRAME_OPTIONS",
        "REFRESH_COOKIE_SECURE",
        "SESSION_COOKIE_SECURE",
        "CSRF_COOKIE_SECURE",
        "SECURE_PROXY_SSL_HEADER",
        "CORS_ALLOWED_ORIGINS",
        "ALLOWED_HOSTS",
    ]

    def load(self, **env):
        """Read the settings in a new process, because they are built at import."""
        code = (
            "import json; from django.conf import settings; "
            f"print(json.dumps({{n: getattr(settings, n) for n in {self.NAMES}}}))"
        )
        result = subprocess.run(
            [sys.executable, "-c", code],
            cwd=settings.BASE_DIR,
            env={**os.environ, "DJANGO_SETTINGS_MODULE": "config.settings", **env},
            capture_output=True,
            text=True,
            check=True,
        )
        return json.loads(result.stdout)

    def test_debug_off(self):
        values = self.load(
            DEBUG="False",
            NUM_PROXIES="1",
            ALLOWED_HOSTS="a.com, b.com",
            CORS_ALLOWED_ORIGINS="https://a.com",
        )
        for name in [
            "SECURE_SSL_REDIRECT",
            "SECURE_CONTENT_TYPE_NOSNIFF",
            "REFRESH_COOKIE_SECURE",
            "SESSION_COOKIE_SECURE",
            "CSRF_COOKIE_SECURE",
        ]:
            with self.subTest(name=name):
                self.assertIs(values[name], True)
        self.assertGreater(values["SECURE_HSTS_SECONDS"], 0)
        self.assertEqual(values["X_FRAME_OPTIONS"], "DENY")
        self.assertEqual(values["SECURE_PROXY_SSL_HEADER"], ["HTTP_X_FORWARDED_PROTO", "https"])
        self.assertEqual(values["ALLOWED_HOSTS"], ["a.com", "b.com"])
        self.assertEqual(values["CORS_ALLOWED_ORIGINS"], ["https://a.com"])

    def test_debug_on_works_without_https(self):
        values = self.load(DEBUG="True", NUM_PROXIES="0")
        self.assertIs(values["SECURE_SSL_REDIRECT"], False)
        self.assertEqual(values["SECURE_HSTS_SECONDS"], 0)
        self.assertIs(values["REFRESH_COOKIE_SECURE"], False)
        self.assertIsNone(values["SECURE_PROXY_SSL_HEADER"])


class PrivateLogTests(SimpleTestCase):
    def format(self, message, exc_info=None, **options):
        record = logging.LogRecord("django", 40, "file.py", 1, message, (), exc_info)
        return PrivateFormatter("%(message)s", **options).format(record)

    def test_search_text_is_removed_from_addresses(self):
        text = self.format('"GET /api/applications?search=ravi%40x.com HTTP/1.1" 200 52')
        self.assertEqual(text, '"GET /api/applications HTTP/1.1" 200 52')

    def test_error_messages_are_hidden_in_production(self):
        phone, email = "98765 43210", "ravi@x.com"
        try:
            try:
                raise KeyError(phone)
            except KeyError as error:
                raise IntegrityError(f"Key (email)=({email}) already exists") from error
        except IntegrityError:
            exc_info = sys.exc_info()
        text = self.format("Internal Server Error", exc_info)
        self.assertIn("IntegrityError (message hidden)", text)
        self.assertIn("KeyError (message hidden)", text)
        self.assertNotIn(phone, text)
        self.assertNotIn(email, text)
        shown = self.format("Internal Server Error", exc_info, hide_error_messages=False)
        self.assertIn(email, shown)
