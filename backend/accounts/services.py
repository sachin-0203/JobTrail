from django.db import IntegrityError, transaction
from rest_framework.exceptions import ValidationError
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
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
    # The lock makes this wait for a password change that is blacklisting the user's tokens.
    user = (
        User.objects.select_for_update().filter(pk=old_token["user_id"], is_active=True).first()
    )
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


@transaction.atomic
def change_password(user, new_password):
    """Set the password and end every session of this user."""
    user = User.objects.select_for_update().get(pk=user.pk)
    user.set_password(new_password)
    user.save(update_fields=["password"])
    tokens = OutstandingToken.objects.filter(user=user, blacklistedtoken__isnull=True)
    BlacklistedToken.objects.bulk_create(
        [BlacklistedToken(token=token) for token in tokens], ignore_conflicts=True
    )


@transaction.atomic
def delete_account(user):
    """Delete the user and everything they own.

    Applications, rounds, companies and usage counts go with the user, because their
    foreign keys cascade. Tokens do not, so they are deleted here.
    """
    OutstandingToken.objects.filter(user=user).delete()
    user.delete()
