import json

from django.core.cache import cache
from django.test import override_settings

from config.logs import PrivateFormatter
from jobs.models import ExtractionUsage

from .base import JobsTestCase, freeze_today
from .test_extraction import REPLY, mock_provider


@override_settings(AI_DAILY_LIMIT=2)
class DailyLimitTests(JobsTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()
        patcher = mock_provider(json.dumps(REPLY))
        self.provider = patcher.start().return_value
        self.addCleanup(patcher.stop)

    def extract(self, text="post"):
        return self.client.post("/api/extract", {"text": text}, format="multipart")

    def test_limit_is_per_user_and_survives_a_restart(self):
        for _ in range(2):
            self.assertEqual(self.extract().status_code, 200)
        cache.clear()  # What a restart does to the hourly limit.
        response = self.extract()
        self.assertEqual(response.status_code, 429)
        self.assertIn("today's limit of 2", response.data["detail"])
        self.assertEqual(self.provider.generate_json.call_count, 2)

        self.client.force_authenticate(self.other_user)
        self.assertEqual(self.extract().status_code, 200)

    def test_a_new_day_starts_again(self):
        with freeze_today():
            self.extract()
            self.extract()
            self.assertEqual(self.extract().status_code, 429)
        self.assertEqual(self.extract().status_code, 200)

    def test_bad_requests_are_not_counted_but_provider_errors_are(self):
        self.extract(text="")
        self.assertFalse(ExtractionUsage.objects.exists())
        self.provider.generate_json.return_value = "not json"
        self.assertEqual(self.extract().status_code, 502)
        self.assertEqual(ExtractionUsage.objects.get().count, 1)

    def test_pasted_text_is_never_logged(self):
        text = "call Ravi on 98765 43210"
        self.provider.generate_json.side_effect = RuntimeError(f"cannot read: {text}")
        self.client.raise_request_exception = False
        with self.assertLogs("django.request", "ERROR") as logs:
            self.assertEqual(self.extract(text=text).status_code, 500)
        logged = "\n".join(PrivateFormatter("%(message)s").format(r) for r in logs.records)
        self.assertIn("RuntimeError (message hidden)", logged)
        self.assertNotIn("98765", logged)
