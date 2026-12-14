from django.db import IntegrityError

from jobs.models import Company

from .base import JobsTestCase


class CompanyTests(JobsTestCase):
    def test_name_is_trimmed_and_matched_in_any_case(self):
        for name in ["  Acme  ", "acme", "ACME "]:
            self.assertEqual(self.post(company=name, role="Engineer").status_code, 201)
        self.assertEqual(Company.objects.get().name, "Acme")

    def test_users_have_separate_companies(self):
        mine = self.add("Acme").company
        theirs = self.add("Acme", user=self.other_user).company
        self.assertNotEqual(mine.id, theirs.id)

    def test_database_rejects_the_same_name_in_another_case(self):
        Company.objects.create(user=self.user, name="Acme")
        with self.assertRaises(IntegrityError):
            Company.objects.create(user=self.user, name="ACME")

    def test_list_is_sorted_by_name(self):
        for name in ["globex", "Acme", "Initech"]:
            self.add(name)
        response = self.client.get("/api/companies")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([c["name"] for c in response.data], ["Acme", "globex", "Initech"])
