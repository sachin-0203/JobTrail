"""Keeps personal data out of the logs.

Search text is part of the web address, and a database error can quote an email
address, so neither is written to the production logs.
"""

import logging
import re
import traceback


class PrivateFormatter(logging.Formatter):
    def __init__(self, *args, hide_error_messages=True, **kwargs):
        super().__init__(*args, **kwargs)
        self.hide_error_messages = hide_error_messages

    def format(self, record):
        # Python keeps the formatted error on the record, for the next formatter to reuse.
        # Drop it both ways, so another formatter's full text is never used here.
        record.exc_text = None
        text = super().format(record)
        record.exc_text = None
        return text

    def formatMessage(self, record):
        # "GET /api/applications?search=ravi HTTP/1.1" loses everything after the "?".
        return re.sub(r"\?[^\s\"]*", "", super().formatMessage(record))

    def formatException(self, exc_info):
        if not self.hide_error_messages:
            return super().formatException(exc_info)
        # The type and the code lines are enough to find a bug. The message may quote data.
        lines = []
        error = exc_info[1]
        while error is not None:
            lines += traceback.format_tb(error.__traceback__)
            lines.append(f"{type(error).__name__} (message hidden)\n")
            error = error.__cause__ or error.__context__
        return "".join(lines).rstrip()


def logging_config(debug):
    return {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "private": {
                "()": PrivateFormatter,
                "format": "{asctime} {levelname} {name}: {message}",
                "style": "{",
                "hide_error_messages": not debug,
            },
        },
        "handlers": {"console": {"class": "logging.StreamHandler", "formatter": "private"}},
        "root": {"handlers": ["console"], "level": "WARNING"},
        "loggers": {
            # Skips the warnings for ordinary 400 and 404 replies.
            "django": {"handlers": ["console"], "level": "ERROR", "propagate": False},
            "django.server": {"handlers": ["console"], "level": "INFO", "propagate": False},
        },
    }
