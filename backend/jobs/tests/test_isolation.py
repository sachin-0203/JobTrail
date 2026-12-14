from .base import JobsTestCase


class IsolationTests(JobsTestCase):
    def setUp(self):
        super().setUp()
        self.theirs = self.add("Secret Corp", "Spy", user=self.other_user)
        self.url = f"/api/applications/{self.theirs.id}"
        self.their_round = self.add_round(
            self.theirs, "Secret round", date="2999-01-01", result="scheduled"
        )
        self.round_url = f"/api/rounds/{self.their_round.id}"

    def test_list_and_search_hide_other_users_applications(self):
        mine = self.add("Acme")
        self.assertEqual([row["id"] for row in self.list().data["results"]], [mine.id])
        self.assertEqual(self.list(search="Secret").data["count"], 0)

    def test_read_is_404(self):
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_edit_is_404_and_changes_nothing(self):
        self.assertEqual(self.patch(self.theirs, role="Changed").status_code, 404)
        self.theirs.refresh_from_db()
        self.assertEqual(self.theirs.role, "Spy")

    def test_delete_is_404_and_deletes_nothing(self):
        self.assertEqual(self.client.delete(self.url).status_code, 404)
        self.theirs.refresh_from_db()  # fails if the row is gone

    def test_companies_hide_other_users_companies(self):
        self.add("Acme")
        names = [company["name"] for company in self.client.get("/api/companies").data]
        self.assertEqual(names, ["Acme"])

    def test_rounds_cannot_be_added(self):
        for path, data in [
            ("rounds", {"name": "Mine"}),
            ("rounds/typical", {}),
            ("rounds/reorder", {"round_ids": [self.their_round.id]}),
        ]:
            with self.subTest(path=path):
                response = self.client.post(f"{self.url}/{path}", data, format="json")
                self.assertEqual(response.status_code, 404)
        self.assertEqual(self.theirs.rounds.count(), 1)

    def test_round_edit_is_404_and_changes_nothing(self):
        response = self.client.patch(self.round_url, {"name": "Changed"}, format="json")
        self.assertEqual(response.status_code, 404)
        self.their_round.refresh_from_db()
        self.assertEqual(self.their_round.name, "Secret round")

    def test_round_delete_is_404_and_deletes_nothing(self):
        self.assertEqual(self.client.delete(self.round_url).status_code, 404)
        self.their_round.refresh_from_db()  # fails if the row is gone

    def test_upcoming_and_summary_hide_other_users_data(self):
        self.assertEqual(self.client.get("/api/rounds/upcoming").data, [])
        self.assertEqual(self.client.get("/api/dashboard/summary").data["total"], 0)

    def test_every_endpoint_needs_a_login(self):
        self.client = self.client_class()
        for method, url in [
            ("get", "/api/applications"),
            ("post", "/api/applications"),
            ("get", self.url),
            ("patch", self.url),
            ("delete", self.url),
            ("get", "/api/companies"),
            ("post", f"{self.url}/rounds"),
            ("post", f"{self.url}/rounds/reorder"),
            ("post", f"{self.url}/rounds/typical"),
            ("patch", self.round_url),
            ("delete", self.round_url),
            ("get", "/api/rounds/upcoming"),
            ("get", "/api/dashboard/summary"),
        ]:
            with self.subTest(method=method, url=url):
                self.assertEqual(getattr(self.client, method)(url).status_code, 401)
