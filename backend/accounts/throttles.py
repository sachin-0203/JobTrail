from rest_framework.throttling import AnonRateThrottle, UserRateThrottle


class LoginRateThrottle(AnonRateThrottle):
    """Limits login attempts per IP. The rate is set in settings.py."""

    scope = "login"


class PasswordCheckThrottle(UserRateThrottle):
    """Limits how often a logged-in user can try their current password."""

    scope = "password"
