from .base import JobsTestCase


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
