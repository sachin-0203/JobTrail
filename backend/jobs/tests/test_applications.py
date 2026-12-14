from jobs.models import Application, Company

from .base import JobsTestCase


class CreateTests(JobsTestCase):
    def test_create_with_only_required_fields(self):
        response = self.post(company="Acme", role="Engineer")

        self.assertEqual(response.status_code, 201)
        application = Application.objects.get()
        self.assertEqual(application.user, self.user)
        self.assertEqual(
            response.data["company"], {"id": application.company_id, "name": "Acme"}
        )
        self.assertEqual(response.data["status"], "saved")
        self.assertIsNone(response.data["deadline"])
        self.assertFalse(response.data["possible_duplicate"])
        self.assertIsNone(response.data["existing_application_id"])

    def test_create_with_all_fields(self):
        data = {
            "role": "Backend Engineer",
            "contact_name": "Meera",
            "email": "hr@acme.com",
            "phone": "+91 98765-43210",
            "location": "Pune",
            "work_mode": "hybrid",
            "experience": "2-4 years",
            "salary": "12 LPA",
            "skills": "Python, Django",
            "link": "https://acme.com/jobs/1",
            "deadline": "2030-02-28",
            "applied_on": "2030-01-15",
            "status": "applied",
            "notes": "Referred by a friend",
        }
        response = self.post(company="Acme", **data)

        self.assertEqual(response.status_code, 201)
        saved = self.client.get(f"/api/applications/{response.data['id']}").data
        self.assertEqual({name: saved[name] for name in data}, data)

    def test_user_in_the_request_is_ignored(self):
        self.post(company="Acme", role="Engineer", user=self.other_user.id)
        self.assertEqual(Application.objects.get().user, self.user)


class DuplicateTests(JobsTestCase):
    def test_same_company_and_role_is_saved_with_a_warning(self):
        existing = self.add("Acme", "Engineer")
        response = self.post(company="ACME", role="engineer")

        self.assertEqual(response.status_code, 201)
        self.assertIs(response.data["possible_duplicate"], True)
        self.assertEqual(response.data["existing_application_id"], existing.id)
        self.assertEqual(Application.objects.count(), 2)

    def test_different_role_or_company_is_not_a_duplicate(self):
        self.add("Acme", "Engineer")
        self.assertFalse(self.post(company="Acme", role="Designer").data["possible_duplicate"])
        self.assertFalse(self.post(company="Globex", role="Engineer").data["possible_duplicate"])

    def test_another_users_application_is_not_a_duplicate(self):
        self.add("Acme", "Engineer", user=self.other_user)
        self.assertFalse(self.post(company="Acme", role="Engineer").data["possible_duplicate"])


class ReadUpdateDeleteTests(JobsTestCase):
    def test_read(self):
        application = self.add(location="Pune")
        response = self.client.get(f"/api/applications/{application.id}")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["location"], "Pune")

    def test_missing_application_is_404(self):
        for pk in [999999, 10**30]:
            with self.subTest(pk=pk):
                self.assertEqual(self.client.get(f"/api/applications/{pk}").status_code, 404)

    def test_update_changes_only_the_given_fields(self):
        application = self.add(location="Pune")
        response = self.patch(application, status="offer")

        self.assertEqual(response.status_code, 200)
        application.refresh_from_db()
        self.assertEqual(application.status, "offer")
        self.assertEqual(application.location, "Pune")
        self.assertEqual(application.company.name, "Acme")

    def test_update_can_clear_optional_fields(self):
        application = self.add(location="Pune", deadline="2030-01-01")
        self.patch(application, location="", deadline=None)
        application.refresh_from_db()
        self.assertEqual((application.location, application.deadline), ("", None))

    def test_update_company_finds_or_creates_it(self):
        application = self.add("Acme")
        globex = self.add("Globex").company

        self.assertEqual(self.patch(application, company="globex").data["company"]["id"], globex.id)
        self.assertEqual(self.patch(application, company="Initech").data["company"]["name"], "Initech")
        self.assertEqual(Company.objects.count(), 3)

    def test_delete_keeps_the_company(self):
        application = self.add()
        response = self.client.delete(f"/api/applications/{application.id}")
        self.assertEqual(response.status_code, 204)
        self.assertFalse(Application.objects.exists())
        self.assertTrue(Company.objects.exists())


class ValidationTests(JobsTestCase):
    def test_company_and_role_are_required(self):
        for data in [{}, {"company": "  ", "role": "  "}]:
            with self.subTest(data=data):
                response = self.post(**data)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(set(response.data), {"company", "role"})

    def test_bad_values_are_reported_on_their_field(self):
        bad_values = [
            ("email", "not-an-email"),
            ("phone", "call me"),
            ("phone", "12345"),
            ("phone", "1234567890123456"),
            ("link", "acme"),
            ("link", "javascript:alert(1)"),
            ("link", "ftp://acme.com/job"),
            ("deadline", "2030-02-30"),
            ("applied_on", "tomorrow"),
            ("status", "unknown"),
            ("status", ""),
            ("work_mode", "moon"),
        ]
        application = self.add()
        for field, value in bad_values:
            with self.subTest(field=field, value=value):
                created = self.post(company="Acme", role="Engineer", **{field: value})
                self.assertEqual(created.status_code, 400)
                self.assertEqual(set(created.data), {field})
                self.assertEqual(self.patch(application, **{field: value}).status_code, 400)
        self.assertEqual(Application.objects.count(), 1)
