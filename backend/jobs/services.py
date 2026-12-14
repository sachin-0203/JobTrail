from django.db import IntegrityError, transaction
from django.db.models import F, Q, Value
from django.db.models.functions import Lower

from .models import Application, Company

# Values allowed in ?ordering=, and what each one sorts by.
ORDERING_FIELDS = {
    "created_at": F("created_at"),
    "deadline": F("deadline"),
    "applied_on": F("applied_on"),
    "company": Lower("company__name"),
}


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
    return Application.objects.filter(user=user).select_related("company")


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

    Returns the new application and the id of an earlier one with the same
    company and role, or None.
    """
    fields = dict(data)
    company = find_or_create_company(user, fields.pop("company"))
    existing = (
        Application.objects.filter(user=user, company=company, role__iexact=fields["role"])
        .order_by("-created_at", "-id")
        .first()
    )
    application = Application.objects.create(user=user, company=company, **fields)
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
