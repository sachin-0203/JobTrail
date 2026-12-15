from django.core.cache import cache
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken

from accounts.models import User
from jobs import services as job_services
from jobs.models import Application, Company, ExtractionUsage, Round
from jobs.services.usage import count_extraction

from .test_auth import COOKIE, PASSWORD, AuthTestCase

NEW_PASSWORD = "another-horse-77"


class LoggedInTestCase(AuthTestCase):
    def setUp(self):
        super().setUp()
        self.user = self.create_user()
        response = self.login()
        self.old_cookie = response.cookies[COOKIE].value
        self.use_access_token(response.data["access"])


class ChangePasswordTests(LoggedInTestCase):
    def change(self, old=PASSWORD, new=NEW_PASSWORD):
        data = {"old_password": old, "new_password": new}
        return self.client.post("/api/auth/change-password", data, format="json")

    def refresh_with(self, cookie):
        self.client.cookies[COOKIE] = cookie
        return self.client.post("/api/auth/refresh")

    def test_change_ends_other_sessions_but_not_this_one(self):
        other_device = self.client_class()
        other_cookie = other_device.post(
            "/api/auth/login", {"email": self.user.email, "password": PASSWORD}, format="json"
        ).cookies[COOKIE].value

        response = self.change()
        self.assertEqual(response.status_code, 200)
        new_cookie = response.cookies[COOKIE].value
        for cookie, status in [(self.old_cookie, 401), (other_cookie, 401), (new_cookie, 200)]:
            with self.subTest(status=status):
                self.assertEqual(self.refresh_with(cookie).status_code, status)
        self.assertEqual(self.login().status_code, 401)
        self.assertEqual(self.login(password=NEW_PASSWORD).status_code, 200)

    def test_other_users_stay_logged_in(self):
        self.create_user(email="ravi@example.com", name="Ravi")
        other_cookie = self.login(email="ravi@example.com").cookies[COOKIE].value
        self.change()
        self.assertEqual(self.refresh_with(other_cookie).status_code, 200)

    def test_wrong_old_password(self):
        response = self.change(old="not-my-password")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(set(response.data), {"old_password"})
        self.assertEqual(self.refresh_with(self.old_cookie).status_code, 200)

    def test_weak_or_unchanged_new_password(self):
        for new in ["short1!", "password123", "1234567890", "asha@example.com", PASSWORD]:
            with self.subTest(new=new):
                cache.clear()  # More attempts than the limit allows.
                response = self.change(new=new)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(set(response.data), {"new_password"})
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(PASSWORD))

    def test_password_guesses_are_limited(self):
        for _ in range(5):
            self.assertEqual(self.change(old="guess").status_code, 400)
        self.assertEqual(self.change().status_code, 429)
        delete = self.client.delete("/api/auth/me", {"password": PASSWORD}, format="json")
        self.assertEqual(delete.status_code, 429)
        self.assertEqual(self.client.get("/api/auth/me").status_code, 200)


class DeleteAccountTests(LoggedInTestCase):
    MODELS = [Application, Company, Round, ExtractionUsage, OutstandingToken]

    def setUp(self):
        super().setUp()
        self.other = self.create_user(email="ravi@example.com", name="Ravi")
        self.login(email="ravi@example.com")
        for user in [self.user, self.other]:
            job_services.create_application(
                user,
                {
                    "company": "Acme",
                    "role": "Engineer",
                    "source_text": "pasted post",
                    "rounds": [{"name": "HR"}],
                },
            )
            count_extraction(user)

    def delete(self, password):
        return self.client.delete("/api/auth/me", {"password": password}, format="json")

    def test_delete_removes_everything_of_this_user_only(self):
        self.client.cookies[COOKIE] = self.old_cookie
        response = self.delete(PASSWORD)

        self.assertEqual(response.status_code, 204)
        self.assertEqual(response.cookies[COOKIE].value, "")
        self.assertEqual(User.objects.get(), self.other)
        for model in self.MODELS:
            with self.subTest(model=model.__name__):
                self.assertEqual(model.objects.count(), 1)
        self.assertEqual(Application.objects.get().user, self.other)

        self.assertEqual(self.client.get("/api/auth/me").status_code, 401)
        self.client.cookies[COOKIE] = self.old_cookie
        self.assertEqual(self.client.post("/api/auth/refresh").status_code, 401)

    def test_wrong_or_missing_password_deletes_nothing(self):
        for password in ["wrong", ""]:
            with self.subTest(password=password):
                response = self.delete(password)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(set(response.data), {"password"})
        self.assertEqual(User.objects.count(), 2)
        self.assertEqual(Application.objects.count(), 2)
