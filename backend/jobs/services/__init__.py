from datetime import time, timedelta

from django.db import IntegrityError, transaction
from django.db.models import Count, F, Max, Q, Value
from django.db.models.functions import Lower
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from jobs.models import Application, Company, Round

# Values allowed in ?ordering=, and what each one sorts by.
ORDERING_FIELDS = {
    "created_at": F("created_at"),
    "deadline": F("deadline"),
    "applied_on": F("applied_on"),
    "company": Lower("company__name"),
}

TYPICAL_ROUNDS = [
    "Applied",
    "HR screening",
    "Online assessment",
    "Technical interview",
    "Final HR round",
]
UPCOMING_LIMIT = 10
DEADLINE_DAYS = 7
DEADLINE_LIMIT = 10
CLOSED_STATUSES = [Application.Status.REJECTED, Application.Status.WITHDRAWN]


def list_companies(user):
    return Company.objects.filter(user=user).order_by(Lower("name"))


def find_company(user, name):
    # Compares with LOWER() in the database, exactly like the unique constraint.
    return (
        Company.objects.filter(user=user)
        .annotate(name_lower=Lower("name"))
        .filter(name_lower=Lower(Value(name)))
        .first()
    )


def find_or_create_company(user, name):
    name = name.strip()
    company = find_company(user, name)
    if company:
        return company
    try:
        with transaction.atomic():
            return Company.objects.create(user=user, name=name)
    except IntegrityError:
        # Another request created the same company a moment ago.
        return find_company(user, name)


def user_applications(user):
    return (
        Application.objects.filter(user=user)
        .select_related("company")
        .prefetch_related("rounds")
    )


def list_applications(user, search="", status="", ordering="-created_at"):
    applications = user_applications(user)
    if search:
        applications = applications.filter(
            Q(company__name__icontains=search)
            | Q(role__icontains=search)
            | Q(location__icontains=search)
            | Q(skills__icontains=search)
        )
    if status:
        applications = applications.filter(status=status)

    field = ORDERING_FIELDS[ordering.removeprefix("-")]
    if ordering.startswith("-"):
        order = field.desc(nulls_last=True)
    else:
        order = field.asc(nulls_last=True)
    # The id keeps pages stable when several rows have the same value.
    return applications.order_by(order, "-id")


@transaction.atomic
def create_application(user, data):
    """Create an application from validated data, where "company" is a name.

    "rounds" is an optional list of round data, saved in the given order.

    Returns the new application and the id of an earlier one with the same
    company and role, or None.
    """
    fields = dict(data)
    rounds = fields.pop("rounds", [])
    company = find_or_create_company(user, fields.pop("company"))
    existing = (
        Application.objects.filter(user=user, company=company, role__iexact=fields["role"])
        .order_by("-created_at", "-id")
        .first()
    )
    application = Application.objects.create(user=user, company=company, **fields)
    Round.objects.bulk_create(
        Round(application=application, order=order, **round)
        for order, round in enumerate(rounds, start=1)
    )
    return application, existing.id if existing else None


@transaction.atomic
def update_application(application, data):
    fields = dict(data)
    if "company" in fields:
        application.company = find_or_create_company(application.user, fields.pop("company"))
    for name, value in fields.items():
        setattr(application, name, value)
    application.save()
    return application


def user_rounds(user):
    return Round.objects.filter(application__user=user)


def list_rounds(application):
    # A new query, so rounds changed after the application was loaded are included.
    return Round.objects.filter(application=application)


def lock_application(application):
    """Make other requests that change the round order wait for this transaction."""
    Application.objects.select_for_update().get(pk=application.pk)


def next_order(application):
    return (list_rounds(application).aggregate(last=Max("order"))["last"] or 0) + 1


def check_round_name_is_free(application, name):
    if list_rounds(application).filter(name__iexact=name).exists():
        raise ValidationError(
            {"name": [f'This application already has a round named "{name}". Use another name.']}
        )


@transaction.atomic
def add_round(application, data):
    lock_application(application)
    check_round_name_is_free(application, data["name"])
    return Round.objects.create(application=application, order=next_order(application), **data)


@transaction.atomic
def update_round(round, data):
    lock_application(round.application)
    # Checked only when the name changes, so older rounds that share a name stay editable.
    if "name" in data and data["name"].lower() != round.name.lower():
        check_round_name_is_free(round.application, data["name"])
    for name, value in data.items():
        setattr(round, name, value)
    round.save(update_fields=[*data, "updated_at"])
    return round


@transaction.atomic
def add_typical_rounds(application):
    """Add the typical rounds that the application does not have yet."""
    lock_application(application)
    existing_names = {round.name.lower() for round in list_rounds(application)}
    missing_names = [name for name in TYPICAL_ROUNDS if name.lower() not in existing_names]
    first_order = next_order(application)
    Round.objects.bulk_create(
        Round(application=application, name=name, order=order)
        for order, name in enumerate(missing_names, start=first_order)
    )
    return list_rounds(application)


@transaction.atomic
def reorder_rounds(application, round_ids):
    lock_application(application)
    rounds = {round.id: round for round in list_rounds(application)}
    if sorted(round_ids) != sorted(rounds):
        raise ValidationError(
            {"round_ids": ["List every round of this application exactly once."]}
        )
    for order, round_id in enumerate(round_ids, start=1):
        rounds[round_id].order = order
    Round.objects.bulk_update(rounds.values(), ["order"])
    return list_rounds(application)


def list_upcoming_rounds(user):
    return (
        user_rounds(user)
        .filter(result=Round.Result.SCHEDULED, date__gte=timezone.localdate())
        .exclude(application__status__in=CLOSED_STATUSES)
        .select_related("application__company")
        .order_by("date", F("time").asc(nulls_last=True), "id")[:UPCOMING_LIMIT]
    )


def get_next_round(application):
    """The earliest upcoming Scheduled round, else the last round, else None.

    Works in Python on application.rounds.all(), so a list that prefetches the
    rounds needs no query per application.
    """
    rounds = list(application.rounds.all())
    today = timezone.localdate()
    upcoming = [
        round
        for round in rounds
        if round.result == Round.Result.SCHEDULED and round.date and round.date >= today
    ]
    if upcoming:
        # Rounds without a time come last on their day, as in list_upcoming_rounds.
        return min(upcoming, key=lambda r: (r.date, r.time is None, r.time or time.min, r.id))
    return rounds[-1] if rounds else None


def list_deadlines_soon(user):
    today = timezone.localdate()
    return (
        Application.objects.filter(
            user=user, deadline__range=(today, today + timedelta(days=DEADLINE_DAYS))
        )
        .exclude(status__in=CLOSED_STATUSES)
        .select_related("company")
        .order_by("deadline", "id")[:DEADLINE_LIMIT]
    )


def get_dashboard_summary(user):
    rows = (
        Application.objects.filter(user=user).values("status").annotate(count=Count("id")).order_by()
    )
    counts = {row["status"]: row["count"] for row in rows}
    by_status = {status: counts.get(status, 0) for status in Application.Status.values}
    return {
        "total": sum(by_status.values()),
        "by_status": by_status,
        "deadlines_soon": list_deadlines_soon(user),
    }
