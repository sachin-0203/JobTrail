from unittest import mock

from jobs.models import Application, Company, Round

from .base import JobsTestCase


class CreateWithRoundsTests(JobsTestCase):
    def assert_nothing_saved(self):
        for model in [Application, Company, Round]:
            self.assertFalse(model.objects.exists())

    def test_rounds_and_source_text_are_saved(self):
        response = self.post(
            company="Acme",
            role="Engineer",
            source_text="Acme is hiring",
            rounds=[
                {"name": "HR", "date": "2030-01-15", "time": "10:00", "result": "scheduled"},
                {"name": "Technical", "date": None, "time": None},
            ],
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            [(r["name"], r["order"], r["result"]) for r in response.data["rounds"]],
            [("HR", 1, "scheduled"), ("Technical", 2, "not_scheduled")],
        )
        application = Application.objects.get()
        self.assertEqual(application.source_text, "Acme is hiring")
        self.assertEqual(application.rounds.count(), 2)

    def test_an_invalid_round_saves_nothing(self):
        for name, bad_round, field in [
            ("no name", {"name": ""}, "name"),
            ("bad date", {"name": "Two", "date": "soon"}, "date"),
            ("time without date", {"name": "Two", "time": "10:00"}, "time"),
            ("repeated name", {"name": "ONE"}, "name"),
        ]:
            with self.subTest(name):
                response = self.post(
                    company="Acme", role="Engineer", rounds=[{"name": "One"}, bad_round]
                )
                self.assertEqual(response.status_code, 400)
                self.assertEqual(set(response.data["rounds"]), {1})  # only the second round
                self.assertEqual(set(response.data["rounds"][1]), {field})
                self.assert_nothing_saved()

    def test_a_database_error_in_the_rounds_saves_nothing(self):
        with mock.patch.object(Round.objects, "bulk_create", side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                self.post(company="Acme", role="Engineer", rounds=[{"name": "One"}])
        self.assert_nothing_saved()

    def test_source_text_limit(self):
        response = self.post(company="Acme", role="Engineer", source_text="x" * 20_001)
        self.assertEqual(set(response.data), {"source_text"})

    def test_list_does_not_include_source_text(self):
        self.add(source_text="long post")
        self.assertNotIn("source_text", self.list().data["results"][0])
