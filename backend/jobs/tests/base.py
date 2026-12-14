from datetime import datetime, timezone
from unittest import mock

from rest_framework.test import APITestCase

from accounts.models import User
from jobs import services

# 20:00 UTC on 9 January is already 10 January in Asia/Kolkata, so "today" is the 10th.
NOW = datetime(2030, 1, 9, 20, 0, tzinfo=timezone.utc)


def freeze_today():
    return mock.patch("django.utils.timezone.now", return_value=NOW)


class JobsTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user("asha@example.com", "Asha", "correct-horse-42")
        self.other_user = User.objects.create_user("ravi@example.com", "Ravi", "correct-horse-42")
        self.client.force_authenticate(self.user)

    def add(self, company="Acme", role="Engineer", user=None, **fields):
        """Create an application directly, without the API."""
        data = {"company": company, "role": role, **fields}
        application, _ = services.create_application(user or self.user, data)
        return application

    def add_round(self, application, name="Interview", **fields):
        return services.add_round(application, {"name": name, **fields})

    def post(self, **data):
        return self.client.post("/api/applications", data, format="json")

    def patch(self, application, **data):
        return self.client.patch(f"/api/applications/{application.id}", data, format="json")

    def list(self, **params):
        return self.client.get("/api/applications", params)
