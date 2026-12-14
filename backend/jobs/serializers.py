import re

from rest_framework import serializers

from .models import Application, Company, Round
from .services import ORDERING_FIELDS, get_next_round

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


class RoundSerializer(serializers.ModelSerializer):
    class Meta:
        model = Round
        fields = [
            "id",
            "order",
            "name",
            "date",
            "time",
            "result",
            "notes",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["order"]  # Changed only by the reorder endpoint.

    def validate(self, attrs):
        # In a PATCH, a missing field keeps its saved value.
        date = attrs.get("date", getattr(self.instance, "date", None))
        time = attrs.get("time", getattr(self.instance, "time", None))
        if time and not date:
            raise serializers.ValidationError({"time": "Add a date as well, or clear the time."})
        return attrs


class RoundSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Round
        fields = ["id", "name", "date", "time", "result"]


class UpcomingRoundSerializer(RoundSerializer):
    application_id = serializers.IntegerField()
    company_name = serializers.CharField(source="application.company.name")
    role = serializers.CharField(source="application.role")

    class Meta(RoundSerializer.Meta):
        fields = [*RoundSerializer.Meta.fields, "application_id", "company_name", "role"]


class ReorderSerializer(serializers.Serializer):
    round_ids = serializers.ListField(child=serializers.IntegerField())


class ApplicationListSerializer(serializers.ModelSerializer):
    """One row of the applications list."""

    company = CompanySummarySerializer()
    next_round = serializers.SerializerMethodField()

    class Meta:
        model = Application
        fields = ["id", *APPLICATION_FIELDS, "created_at", "updated_at", "next_round"]
        read_only_fields = fields

    def get_next_round(self, application):
        next_round = get_next_round(application)
        return RoundSummarySerializer(next_round).data if next_round else None


class ApplicationDetailSerializer(serializers.ModelSerializer):
    """A single application with all its rounds."""

    company = CompanySummarySerializer()
    rounds = RoundSerializer(many=True)

    class Meta:
        model = Application
        fields = ["id", *APPLICATION_FIELDS, "created_at", "updated_at", "rounds"]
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
