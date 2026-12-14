from datetime import timedelta

from django.conf import settings
from django.core.cache import cache
from django.db import IntegrityError
from django.test import override_settings
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.models import User

PASSWORD = "correct-horse-42"
COOKIE = settings.REFRESH_COOKIE_NAME


class AuthTestCase(APITestCase):
    def setUp(self):
        cache.clear()  # Login attempts are counted in the cache.

    def create_user(self, email="asha@example.com", name="Asha"):
        return User.objects.create_user(email=email, name=name, password=PASSWORD)

    def login(self, email="asha@example.com", password=PASSWORD, **extra):
        data = {"email": email, "password": password}
        return self.client.post("/api/auth/login", data, format="json", **extra)

    def use_access_token(self, token):
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")


class RegisterTests(AuthTestCase):
    def register(self, **changes):
        data = {"name": "Asha", "email": "asha@example.com", "password": PASSWORD, **changes}
        return self.client.post("/api/auth/register", data, format="json")

    def test_register_creates_user_and_starts_session(self):
        response = self.register(email="Asha@Example.com")

        self.assertEqual(response.status_code, 201)
        user = User.objects.get()
        self.assertEqual(user.email, "asha@example.com")
        self.assertTrue(user.check_password(PASSWORD))
        self.assertEqual(
            response.data["user"], {"id": user.id, "email": "asha@example.com", "name": "Asha"}
        )
        self.assertIn("access", response.data)
        self.assertNotIn("refresh", response.data)
        self.assertIn(COOKIE, response.cookies)

    def test_duplicate_email_is_rejected_in_any_case(self):
        self.create_user()
        for email in ["asha@example.com", "ASHA@Example.COM"]:
            with self.subTest(email=email):
                response = self.register(email=email)
                self.assertEqual(response.status_code, 400)
                self.assertIn("already exists", response.data["email"][0])
        self.assertEqual(User.objects.count(), 1)

    def test_database_rejects_same_email_in_different_case(self):
        self.create_user()
        with self.assertRaises(IntegrityError):
            User.objects.bulk_create([User(email="ASHA@example.com", name="Other")])

    def test_short_password_is_rejected(self):
        response = self.register(password="x7#kQ2z")  # 7 characters
        self.assertEqual(response.status_code, 400)
        self.assertIn("at least 8 characters", response.data["password"][0])
        self.assertFalse(User.objects.exists())

    def test_common_password_is_rejected(self):
        response = self.register(password="password123")
        self.assertEqual(response.status_code, 400)
        self.assertIn("password", response.data)

    def test_missing_fields_are_reported(self):
        response = self.client.post("/api/auth/register", {}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(set(response.data), {"name", "email", "password"})


class LoginTests(AuthTestCase):
    def test_login_returns_access_token_and_sets_cookie(self):
        self.create_user()
        response = self.login(email="ASHA@example.com")

        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)
        self.assertNotIn("refresh", response.data)
        cookie = response.cookies[COOKIE]
        self.assertTrue(cookie["httponly"])
        self.assertEqual(cookie["samesite"], "Strict")
        self.assertEqual(cookie["path"], "/api/auth/")
        self.assertEqual(cookie["max-age"], 7 * 24 * 60 * 60)

    def test_cookie_secure_flag_follows_setting(self):
        self.create_user()
        for secure in [True, False]:
            with self.subTest(secure=secure), override_settings(REFRESH_COOKIE_SECURE=secure):
                self.assertEqual(bool(self.login().cookies[COOKIE]["secure"]), secure)

    def test_wrong_password_and_unknown_email_get_the_same_error(self):
        self.create_user()
        wrong_password = self.login(password="not-the-password")
        unknown_email = self.login(email="nobody@example.com")

        self.assertEqual(wrong_password.status_code, 401)
        self.assertEqual(unknown_email.status_code, 401)
        self.assertEqual(wrong_password.data, unknown_email.data)
        self.assertNotIn(COOKIE, wrong_password.cookies)

    def test_inactive_user_cannot_log_in(self):
        user = self.create_user()
        user.is_active = False
        user.save()
        self.assertEqual(self.login().status_code, 401)

    def test_sixth_attempt_in_a_minute_is_blocked(self):
        self.create_user()
        for _ in range(5):
            self.assertEqual(self.login(password="wrong").status_code, 401)
        blocked = self.login()
        self.assertEqual(blocked.status_code, 429)
        self.assertIn("Too many login attempts", blocked.data["detail"])

        # A made-up forwarded address does not help, but another IP is not affected.
        self.assertEqual(self.login(HTTP_X_FORWARDED_FOR="10.0.0.9").status_code, 429)
        self.assertEqual(self.login(REMOTE_ADDR="10.0.0.9").status_code, 200)


class RefreshTests(AuthTestCase):
    def test_refresh_with_cookie_returns_access_and_rotates_cookie(self):
        self.create_user()
        old_cookie = self.login().cookies[COOKIE].value
        response = self.client.post("/api/auth/refresh")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(set(response.data), {"access"})
        self.assertNotEqual(response.cookies[COOKIE].value, old_cookie)
        self.use_access_token(response.data["access"])
        self.assertEqual(self.client.get("/api/auth/me").status_code, 200)

    def test_rotated_token_cannot_be_used_again(self):
        self.create_user()
        old_cookie = self.login().cookies[COOKIE].value
        self.client.post("/api/auth/refresh")
        self.client.cookies[COOKIE] = old_cookie
        self.assertEqual(self.client.post("/api/auth/refresh").status_code, 401)

    def test_refresh_without_cookie_is_rejected(self):
        self.assertEqual(self.client.post("/api/auth/refresh").status_code, 401)

    def test_invalid_expired_and_access_tokens_are_rejected(self):
        user = self.create_user()
        expired = RefreshToken.for_user(user)
        expired.set_exp(lifetime=-timedelta(seconds=1))
        access = RefreshToken.for_user(user).access_token
        for token in ["not-a-token", str(expired), str(access)]:
            with self.subTest(token=token[:12]):
                self.client.cookies[COOKIE] = token
                self.assertEqual(self.client.post("/api/auth/refresh").status_code, 401)

    def test_inactive_user_cannot_refresh(self):
        user = self.create_user()
        self.login()
        User.objects.filter(pk=user.pk).update(is_active=False)
        self.assertEqual(self.client.post("/api/auth/refresh").status_code, 401)


class LogoutTests(AuthTestCase):
    def test_logout_clears_cookie_and_blacklists_token(self):
        self.create_user()
        old_cookie = self.login().cookies[COOKIE].value
        response = self.client.post("/api/auth/logout")

        self.assertEqual(response.status_code, 204)
        self.assertEqual(response.cookies[COOKIE].value, "")
        self.assertEqual(response.cookies[COOKIE]["path"], "/api/auth/")
        self.client.cookies[COOKIE] = old_cookie
        self.assertEqual(self.client.post("/api/auth/refresh").status_code, 401)

    def test_logout_without_cookie_succeeds(self):
        self.assertEqual(self.client.post("/api/auth/logout").status_code, 204)


class MeTests(AuthTestCase):
    def test_me_requires_a_token(self):
        self.assertEqual(self.client.get("/api/auth/me").status_code, 401)

    def test_refresh_cookie_alone_is_not_enough(self):
        self.create_user()
        self.login()
        self.assertEqual(self.client.get("/api/auth/me").status_code, 401)

    def test_me_returns_only_the_caller(self):
        self.create_user()
        self.create_user(email="ravi@example.com", name="Ravi")
        for email, name in [("asha@example.com", "Asha"), ("ravi@example.com", "Ravi")]:
            with self.subTest(email=email):
                self.use_access_token(self.login(email=email).data["access"])
                response = self.client.get("/api/auth/me")
                self.assertEqual(set(response.data), {"id", "email", "name"})
                self.assertEqual((response.data["email"], response.data["name"]), (email, name))
