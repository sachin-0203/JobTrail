import json

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from jobs.services.extraction import extract_job
from jobs.services.providers.base import AIError

POSTS_DIR = settings.BASE_DIR / "tests" / "fixtures" / "posts"


def normalize(value):
    """Ignore upper and lower case, and repeated spaces, when comparing."""
    if isinstance(value, list):
        return [normalize(item) for item in value]
    if isinstance(value, dict):
        return {key: normalize(item) for key, item in value.items()}
    return " ".join(value.lower().split())


class Command(BaseCommand):
    help = (
        "Run the real AI provider on every post in tests/fixtures/posts and compare the result "
        "with the expected JSON. Each post is one paid or quota-limited API call."
    )

    def add_arguments(self, parser):
        parser.add_argument("names", nargs="*", help="Run only these posts, such as post_01")

    def handle(self, *args, names, **options):
        paths = sorted(POSTS_DIR.glob("*.txt"))
        if names:
            paths = [path for path in paths if path.stem in names]
        if not paths:
            raise CommandError(f"No matching .txt files in {POSTS_DIR}")

        matched = total = failed = 0
        for path in paths:
            self.stdout.write(self.style.MIGRATE_HEADING(f"\n{path.stem}"))
            expected = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
            try:
                extracted = extract_job(path.read_text(encoding="utf-8"), None, None)
            except AIError as error:
                failed += 1
                self.stdout.write(self.style.ERROR(f"  FAILED: {error}"))
                continue
            for field, value in expected.items():
                if field == "notes":
                    # Notes are free text, so there is no single right answer to count.
                    self.stdout.write(f"  --   notes (not counted): {extracted['notes']!r}")
                    continue
                is_match = normalize(value) == normalize(extracted[field])
                total += 1
                matched += is_match
                if is_match:
                    self.stdout.write(self.style.SUCCESS(f"  OK   {field}: {value!r}"))
                else:
                    self.stdout.write(self.style.WARNING(f"  DIFF {field}"))
                    self.stdout.write(f"         expected:  {value!r}")
                    self.stdout.write(f"         extracted: {extracted[field]!r}")

        self.stdout.write(f"\n{matched} of {total} fields match. {failed} posts failed.")
