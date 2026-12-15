import csv

COLUMNS = [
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
    "rounds",
]
# Spreadsheets can run a cell that starts with one of these as a formula.
FORMULA_STARTS = ("=", "+", "-", "@", "\t", "\r")


class Echo:
    """A file for csv.writer that returns each line instead of storing it."""

    def write(self, value):
        return value


def safe_cell(value):
    text = "" if value is None else str(value)
    return f"'{text}" if text.startswith(FORMULA_STARTS) else text


def format_round(round):
    when = " ".join(
        part
        for part in [
            round.date.isoformat() if round.date else "",
            round.time.strftime("%H:%M") if round.time else "",
        ]
        if part
    )
    result = round.get_result_display()
    return f"{round.name} ({result}, {when})" if when else f"{round.name} ({result})"


def application_row(application):
    special = {
        "company": application.company.name,
        "work_mode": application.get_work_mode_display(),
        "status": application.get_status_display(),
        "rounds": " | ".join(format_round(round) for round in application.rounds.all()),
    }
    return [
        safe_cell(special[name] if name in special else getattr(application, name))
        for name in COLUMNS
    ]


def stream_csv(applications):
    """Yield the CSV line by line, so a long list is never all in memory."""
    writer = csv.writer(Echo())
    yield "﻿"  # The byte order mark tells Excel that the file is UTF-8.
    yield writer.writerow(COLUMNS)
    for application in applications.iterator(chunk_size=500):
        yield writer.writerow(application_row(application))
