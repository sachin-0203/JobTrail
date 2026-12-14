"""Format checks shared by the serializers and the extraction service."""

import re

from django.core.exceptions import ValidationError
from django.core.validators import URLValidator, validate_email


def is_valid_email(value):
    try:
        validate_email(value)
    except ValidationError:
        return False
    return True


def is_valid_phone(value):
    digits = re.sub(r"[^0-9]", "", value)
    return bool(re.fullmatch(r"[0-9+\-(). ]+", value)) and 7 <= len(digits) <= 15


def is_web_link(value):
    try:
        URLValidator(schemes=["http", "https"])(value)
    except ValidationError:
        return False
    return True
