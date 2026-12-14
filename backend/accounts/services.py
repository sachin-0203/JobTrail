from django.db import IntegrityError, transaction
from rest_framework.exceptions import ValidationError
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User

DUPLICATE_EMAIL_MESSAGE = "An account with this email already exists."


def register_user(email, name, password):
    try:
        with transaction.atomic():
            return User.objects.create_user(email=email, name=name, password=password)
    except IntegrityError:
        # Two requests with the same email can both pass the serializer check.
        raise ValidationError({"email": [DUPLICATE_EMAIL_MESSAGE]})


def create_refresh_token(user):
    return RefreshToken.for_user(user)


@transaction.atomic
def rotate_refresh_token(raw_token):
    """Blacklist the given refresh token and return a new one.

    Raises TokenError if the token is invalid, expired or already used.
    """
    old_token = RefreshToken(raw_token)
    user = User.objects.filter(pk=old_token["user_id"], is_active=True).first()
    if user is None:
        raise TokenError("No active account for this token.")

    _, created = old_token.blacklist()
    if not created:
        # Another request used this token at the same moment.
        raise TokenError("Token is blacklisted.")
    return create_refresh_token(user)


def revoke_refresh_token(raw_token):
    """Blacklist the token. An invalid or expired token is already unusable."""
    try:
        RefreshToken(raw_token).blacklist()
    except TokenError:
        pass
