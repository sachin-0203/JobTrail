from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from .models import User
from .services import DUPLICATE_EMAIL_MESSAGE


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "name"]


def check_new_password(password, user, field):
    """Apply Django's password validators and report problems on the given field."""
    try:
        validate_password(password, user)
    except DjangoValidationError as error:
        raise serializers.ValidationError({field: error.messages})


class RegisterSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=150)
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(max_length=128, trim_whitespace=False, write_only=True)

    def validate_email(self, value):
        email = value.lower()
        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError(DUPLICATE_EMAIL_MESSAGE)
        return email

    def validate(self, attrs):
        # The user is not saved here. It lets Django compare the password to the name and email.
        user = User(email=attrs["email"], name=attrs["name"])
        check_new_password(attrs["password"], user, "password")
        return attrs


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(trim_whitespace=False, write_only=True)


class CurrentPasswordField(serializers.CharField):
    """Accepts only the logged-in user's current password."""

    def __init__(self, **kwargs):
        super().__init__(trim_whitespace=False, write_only=True, **kwargs)

    def to_internal_value(self, data):
        password = super().to_internal_value(data)
        if not self.context["request"].user.check_password(password):
            raise serializers.ValidationError("This is not your current password.")
        return password


class ChangePasswordSerializer(serializers.Serializer):
    old_password = CurrentPasswordField()
    new_password = serializers.CharField(max_length=128, trim_whitespace=False, write_only=True)

    def validate(self, attrs):
        if attrs["new_password"] == attrs["old_password"]:
            raise serializers.ValidationError(
                {"new_password": ["Choose a password that is different from the old one."]}
            )
        check_new_password(attrs["new_password"], self.context["request"].user, "new_password")
        return attrs


class DeleteAccountSerializer(serializers.Serializer):
    password = CurrentPasswordField()
