from rest_framework import serializers

from .models import Application, Company, Round
from .services import ORDERING_FIELDS, get_next_round
from .uploads import MAX_IMAGE_BYTES, get_image_mime
from .validators import is_valid_phone

MAX_SOURCE_TEXT = 20_000
MAX_ROUNDS_ON_CREATE = 50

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


class DeadlineSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source="company.name")

    class Meta:
        model = Application
        fields = ["id", "company_name", "role", "deadline", "status"]


class DashboardSummarySerializer(serializers.Serializer):
    total = serializers.IntegerField()
    by_status = serializers.DictField(child=serializers.IntegerField())
    deadlines_soon = DeadlineSerializer(many=True)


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
        fields = ["id", *APPLICATION_FIELDS, "source_text", "created_at", "updated_at", "rounds"]
        read_only_fields = fields


class ApplicationInputSerializer(serializers.ModelSerializer):
    """What the API accepts. The company is given by name."""

    company = serializers.CharField(max_length=200)

    class Meta:
        model = Application
        fields = APPLICATION_FIELDS

    def validate_phone(self, value):
        if value and not is_valid_phone(value):
            raise serializers.ValidationError(
                "Enter a valid phone number with 7 to 15 digits, such as +91 98765 43210."
            )
        return value

    def validate_link(self, value):
        if value and not value.lower().startswith(("http://", "https://")):
            raise serializers.ValidationError("The link must start with http:// or https://.")
        return value


class ApplicationCreateSerializer(ApplicationInputSerializer):
    """Also accepts the pasted text and rounds, which are saved with the application."""

    source_text = serializers.CharField(
        max_length=MAX_SOURCE_TEXT, required=False, allow_blank=True
    )
    rounds = RoundSerializer(many=True, required=False, max_length=MAX_ROUNDS_ON_CREATE)

    class Meta(ApplicationInputSerializer.Meta):
        fields = [*APPLICATION_FIELDS, "source_text", "rounds"]

    def validate_rounds(self, rounds):
        names = [round["name"].lower() for round in rounds]
        # Keyed by position, like the errors DRF reports for a list.
        errors = {
            index: {"name": ["Another round already has this name."]}
            for index, name in enumerate(names)
            if name in names[:index]
        }
        if errors:
            raise serializers.ValidationError(errors)
        return rounds


class ExtractSerializer(serializers.Serializer):
    text = serializers.CharField(max_length=MAX_SOURCE_TEXT, required=False, allow_blank=True)
    image = serializers.FileField(required=False)

    def validate_image(self, image):
        if image.size > MAX_IMAGE_BYTES:
            raise serializers.ValidationError("The image is too large. The limit is 5 MB.")
        self.image_mime = get_image_mime(image)
        if self.image_mime is None:
            raise serializers.ValidationError("Upload a valid PNG, JPG or WebP image.")
        return image

    def validate(self, attrs):
        if not attrs.get("text") and not attrs.get("image"):
            raise serializers.ValidationError("Paste the job post or add a screenshot.")
        return attrs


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
