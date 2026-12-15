from .base import JobsTestCase, freeze_today


class ListTests(JobsTestCase):
    def roles(self, **params):
        response = self.list(**params)
        self.assertEqual(response.status_code, 200, response.data)
        return [row["role"] for row in response.data["results"]]

    def test_newest_first_by_default(self):
        for role in ["first", "second", "third"]:
            self.add(role=role)
        self.assertEqual(self.roles(), ["third", "second", "first"])

    def test_search_covers_company_role_location_and_skills(self):
        self.add("Acme", "one")
        self.add("Globex", "two", location="Pune")
        self.add("Initech", "three", skills="Python, Django")
        for search, expected in [
            ("ACM", ["one"]),
            ("TWO", ["two"]),
            ("pun", ["two"]),
            (" django ", ["three"]),
            ("nothing", []),
            ("", ["three", "two", "one"]),
        ]:
            with self.subTest(search=search):
                self.assertEqual(self.roles(search=search), expected)

    def test_status_filter_works_with_search(self):
        self.add("Acme", "one", status="applied")
        self.add("Acme", "two", status="offer")
        self.add("Globex", "three", status="applied")
        self.assertEqual(self.roles(status="applied"), ["three", "one"])
        self.assertEqual(self.roles(status="applied", search="acme"), ["one"])

    def test_ordering(self):
        self.add("beta", "b", deadline="2030-01-02", applied_on="2029-01-01")
        self.add("Alpha", "a", deadline="2030-01-01", applied_on="2029-01-02")
        self.add("Gamma", "none")  # no dates: always last when sorting by date
        for ordering, expected in [
            ("created_at", ["b", "a", "none"]),
            ("-created_at", ["none", "a", "b"]),
            ("deadline", ["a", "b", "none"]),
            ("-deadline", ["b", "a", "none"]),
            ("applied_on", ["b", "a", "none"]),
            ("-applied_on", ["a", "b", "none"]),
            ("company", ["a", "b", "none"]),
            ("-company", ["none", "b", "a"]),
        ]:
            with self.subTest(ordering=ordering):
                self.assertEqual(self.roles(ordering=ordering), expected)

    def test_unknown_status_and_ordering_are_rejected(self):
        for params in [{"status": "nope"}, {"ordering": "user"}]:
            with self.subTest(params=params):
                response = self.list(**params)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(set(response.data), set(params))

    def test_pagination(self):
        for number in range(21):
            self.add(role=f"role {number}")
        first, second = self.list(), self.list(page=2)

        self.assertEqual(first.data["count"], 21)
        self.assertEqual(len(first.data["results"]), 20)
        self.assertEqual([row["role"] for row in second.data["results"]], ["role 0"])
        self.assertIsNone(second.data["next"])
        self.assertEqual(self.list(page=3).status_code, 404)

    def test_page_size_is_capped_at_fifty(self):
        for number in range(52):
            self.add(role=f"role {number}")
        for page_size, expected in [("5", 5), ("50", 50), ("1000", 50), ("x", 20)]:
            with self.subTest(page_size=page_size):
                self.assertEqual(len(self.list(page_size=page_size).data["results"]), expected)


class NextRoundTests(JobsTestCase):
    def setUp(self):
        super().setUp()
        patcher = freeze_today()  # today is 2030-01-10
        patcher.start()
        self.addCleanup(patcher.stop)
        self.application = self.add()

    def next_round(self):
        return self.list().data["results"][0]["next_round"]

    def test_null_without_rounds(self):
        self.assertIsNone(self.next_round())

    def test_earliest_scheduled_round_from_today(self):
        for name, date, time, result in [
            ("past", "2030-01-09", None, "scheduled"),
            ("later", "2030-01-12", None, "scheduled"),
            ("today, no time", "2030-01-10", None, "scheduled"),
            ("today", "2030-01-10", "18:00", "scheduled"),
            ("not scheduled", "2030-01-10", "08:00", "waiting"),
        ]:
            self.add_round(self.application, name, date=date, time=time, result=result)
        next_round = self.next_round()
        self.assertEqual(next_round["name"], "today")
        self.assertEqual(set(next_round), {"id", "name", "date", "time", "result"})

    def test_latest_round_by_order_when_nothing_is_upcoming(self):
        self.add_round(self.application, "first", date="2030-01-09", result="scheduled")
        self.add_round(self.application, "second", date="2030-01-05", result="cleared")
        self.assertEqual(self.next_round()["name"], "second")

    def test_query_count_does_not_grow_with_the_list(self):
        self.add_round(self.application)
        with self.assertNumQueries(3):  # count, applications with companies, rounds
            self.list()
        for number in range(5):
            self.add_round(self.add(f"Company {number}"))
        with self.assertNumQueries(3):
            self.list()
