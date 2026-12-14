from rest_framework.test import APITestCase

from accounts.models import User
from jobs import services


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

    def post(self, **data):
        return self.client.post("/api/applications", data, format="json")

    def patch(self, application, **data):
        return self.client.patch(f"/api/applications/{application.id}", data, format="json")

    def list(self, **params):
        return self.client.get("/api/applications", params)
