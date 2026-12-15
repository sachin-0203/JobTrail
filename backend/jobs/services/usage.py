from django.conf import settings
from django.db.models import F
from django.utils import timezone
from rest_framework.exceptions import Throttled

from jobs.models import ExtractionUsage


def count_extraction(user):
    """Count one AI request for today, or raise Throttled when the day's limit is used up.

    This is stored in the database, so a restart does not reset it.
    """
    limit = settings.AI_DAILY_LIMIT
    usage, _ = ExtractionUsage.objects.get_or_create(user=user, date=timezone.localdate())
    # One UPDATE checks and counts, so requests at the same moment cannot pass the limit.
    counted = ExtractionUsage.objects.filter(pk=usage.pk, count__lt=limit).update(
        count=F("count") + 1
    )
    if not counted:
        raise Throttled(
            detail=f"You have reached today's limit of {limit} extractions. Try again tomorrow."
        )
