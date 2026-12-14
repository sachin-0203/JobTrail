from .base import JobsTestCase


class IsolationTests(JobsTestCase):
    def setUp(self):
        super().setUp()
        self.theirs = self.add("Secret Corp", "Spy", user=self.other_user)
        self.url = f"/api/applications/{self.theirs.id}"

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

    def test_every_endpoint_needs_a_login(self):
        self.client = self.client_class()
        for method, url in [
            ("get", "/api/applications"),
            ("post", "/api/applications"),
            ("get", self.url),
            ("patch", self.url),
            ("delete", self.url),
            ("get", "/api/companies"),
        ]:
            with self.subTest(method=method, url=url):
                self.assertEqual(getattr(self.client, method)(url).status_code, 401)
