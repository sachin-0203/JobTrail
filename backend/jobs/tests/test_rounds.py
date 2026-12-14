from jobs.models import Round

from .base import JobsTestCase

TYPICAL = [
    "Applied",
    "HR screening",
    "Online assessment",
    "Technical interview",
    "Final HR round",
]


class RoundTestCase(JobsTestCase):
    def setUp(self):
        super().setUp()
        self.application = self.add()
        self.url = f"/api/applications/{self.application.id}"

    def post_round(self, **data):
        return self.client.post(f"{self.url}/rounds", data, format="json")

    def patch_round(self, round, **data):
        return self.client.patch(f"/api/rounds/{round.id}", data, format="json")

    def saved(self):
        """(name, order) of every round, as the detail endpoint returns them."""
        rounds = self.client.get(self.url).data["rounds"]
        return [(round["name"], round["order"]) for round in rounds]


class RoundCrudTests(RoundTestCase):
    def test_create_with_only_a_name(self):
        response = self.post_round(name="HR screening")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["order"], 1)
        self.assertEqual(response.data["result"], "not_scheduled")
        self.assertEqual(self.saved(), [("HR screening", 1)])

    def test_create_with_all_fields(self):
        data = {
            "name": "Technical",
            "date": "2030-01-15",
            "time": "14:30:00",
            "result": "scheduled",
            "notes": "Bring laptop",
        }
        response = self.post_round(**data)
        self.assertEqual(response.status_code, 201)
        self.assertEqual({name: response.data[name] for name in data}, data)

    def test_new_round_goes_after_the_highest_order(self):
        first = self.add_round(self.application, "one")
        self.add_round(self.application, "two")
        first.delete()
        self.post_round(name="three", order=1)  # a given order is ignored
        self.assertEqual(self.saved(), [("two", 2), ("three", 3)])

    def test_update(self):
        round = self.add_round(self.application, "Technical")
        response = self.patch_round(round, result="cleared", order=9)
        self.assertEqual(response.status_code, 200)
        round.refresh_from_db()
        self.assertEqual((round.name, round.result, round.order), ("Technical", "cleared", 1))

    def test_delete(self):
        round = self.add_round(self.application)
        self.assertEqual(self.client.delete(f"/api/rounds/{round.id}").status_code, 204)
        self.assertFalse(Round.objects.exists())

    def test_deleting_the_application_deletes_its_rounds(self):
        self.add_round(self.application)
        self.client.delete(self.url)
        self.assertFalse(Round.objects.exists())

    def test_bad_values_are_reported_on_their_field(self):
        for field, value in [
            ("name", "  "),
            ("date", "2030-02-30"),
            ("time", "25:00"),
            ("result", "maybe"),
        ]:
            with self.subTest(field=field):
                response = self.post_round(**{"name": "Technical", field: value})
                self.assertEqual(response.status_code, 400)
                self.assertEqual(set(response.data), {field})

    def test_adding_a_name_twice_is_rejected_in_any_case(self):
        self.add_round(self.application, "Applied")
        for name in ["Applied", " applied "]:
            with self.subTest(name=name):
                response = self.post_round(name=name)
                self.assertEqual(response.status_code, 400)
                self.assertIn("already has a round named", response.data["name"][0])
        self.assertEqual(self.saved(), [("Applied", 1)])

    def test_the_same_name_is_fine_on_another_application(self):
        self.add_round(self.add(role="Other"), "Applied")
        self.assertEqual(self.post_round(name="Applied").status_code, 201)

    def test_renaming_to_an_existing_name_is_rejected(self):
        self.add_round(self.application, "Applied")
        round = self.add_round(self.application, "HR")
        self.assertEqual(set(self.patch_round(round, name="APPLIED").data), {"name"})
        self.assertEqual(self.patch_round(round, name="hr").data["name"], "hr")

    def test_rounds_that_already_share_a_name_can_still_be_edited(self):
        self.add_round(self.application, "Applied")
        twin = Round.objects.create(application=self.application, name="applied", order=2)
        response = self.patch_round(twin, name="applied", result="cleared")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["result"], "cleared")

    def test_time_needs_a_date(self):
        self.assertEqual(set(self.post_round(name="x", time="10:00").data), {"time"})

        round = self.add_round(self.application, date="2030-01-15", time="10:00")
        self.assertEqual(self.patch_round(round, date=None).status_code, 400)
        self.assertEqual(self.patch_round(round, time="11:00").status_code, 200)
        self.assertEqual(self.patch_round(round, date=None, time=None).status_code, 200)


class ReorderTests(RoundTestCase):
    def setUp(self):
        super().setUp()
        self.ids = [self.add_round(self.application, name).id for name in ["a", "b", "c"]]

    def reorder(self, round_ids):
        return self.client.post(
            f"{self.url}/rounds/reorder", {"round_ids": round_ids}, format="json"
        )

    def test_valid_order_is_saved(self):
        a, b, c = self.ids
        response = self.reorder([c, a, b])
        self.assertEqual(response.status_code, 200)
        self.assertEqual([round["name"] for round in response.data], ["c", "a", "b"])
        self.assertEqual(self.saved(), [("c", 1), ("a", 2), ("b", 3)])

    def test_wrong_lists_are_rejected_and_change_nothing(self):
        a, b, c = self.ids
        own_other = self.add_round(self.add(role="Other")).id
        foreign = self.add_round(self.add(user=self.other_user)).id
        for name, round_ids in {
            "missing": [c, b],
            "repeated": [c, b, a, a],
            "other application": [c, b, a, own_other],
            "other user": [c, b, foreign],
            "empty": [],
            "not a number": [c, b, "x"],
            "not a list": "abc",
        }.items():
            with self.subTest(name):
                response = self.reorder(round_ids)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(set(response.data), {"round_ids"})
        self.assertEqual(self.saved(), [("a", 1), ("b", 2), ("c", 3)])


class TypicalRoundsTests(RoundTestCase):
    def add_typical(self):
        response = self.client.post(f"{self.url}/rounds/typical")
        self.assertEqual(response.status_code, 200)
        return [(round["name"], round["order"]) for round in response.data]

    def test_running_twice_adds_no_duplicates(self):
        expected = list(zip(TYPICAL, range(1, 6)))
        self.assertEqual(self.add_typical(), expected)
        self.assertEqual(self.add_typical(), expected)
        self.assertEqual(self.saved(), expected)

    def test_existing_names_are_skipped_in_any_case(self):
        self.add_round(self.application, "hr SCREENING")
        self.assertEqual(
            self.add_typical(),
            [
                ("hr SCREENING", 1),
                ("Applied", 2),
                ("Online assessment", 3),
                ("Technical interview", 4),
                ("Final HR round", 5),
            ],
        )
