import re

from rest_framework import serializers

from .models import Application, Company
from .services import ORDERING_FIELDS

APPLICATION_FIELDS = [
    "company",
    "role",
    "contact_name",
    "email",
    "phone",
    "location",
    "work_mode",
    "experience",
    "salary",
    "skills",
    "link",
    "deadline",
    "applied_on",
    "status",
    "notes",
]


class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = ["id", "name", "website"]


class CompanySummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = ["id", "name"]


class ApplicationSerializer(serializers.ModelSerializer):
    """What the API returns."""

    company = CompanySummarySerializer()

    class Meta:
        model = Application
        fields = ["id", *APPLICATION_FIELDS, "created_at", "updated_at"]
        read_only_fields = fields


class ApplicationInputSerializer(serializers.ModelSerializer):
    """What the API accepts. The company is given by name."""

    company = serializers.CharField(max_length=200)

    class Meta:
        model = Application
        fields = APPLICATION_FIELDS

    def validate_phone(self, value):
        digits = re.sub(r"[^0-9]", "", value)
        if value and not (re.fullmatch(r"[0-9+\-(). ]+", value) and 7 <= len(digits) <= 15):
            raise serializers.ValidationError(
                "Enter a valid phone number with 7 to 15 digits, such as +91 98765 43210."
            )
        return value

    def validate_link(self, value):
        if value and not value.lower().startswith(("http://", "https://")):
            raise serializers.ValidationError("The link must start with http:// or https://.")
        return value


class ApplicationListQuerySerializer(serializers.Serializer):
    """Checks the query string of the applications list."""

    search = serializers.CharField(required=False, allow_blank=True, max_length=200)
    status = serializers.ChoiceField(
        choices=Application.Status.choices, required=False, allow_blank=True
    )
    ordering = serializers.ChoiceField(
        choices=[*ORDERING_FIELDS, *(f"-{name}" for name in ORDERING_FIELDS)],
        default="-created_at",
    )
