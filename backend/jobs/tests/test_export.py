import csv
import io
from datetime import date, time

from django.test import SimpleTestCase

from jobs.services.export import COLUMNS, safe_cell

from .base import JobsTestCase


class SafeCellTests(SimpleTestCase):
    def test_formula_starts_are_quoted(self):
        for value in ["=1+1", "+91 98765", "-5", "@SUM(A1)", "\tx", "\rx"]:
            with self.subTest(value=value):
                self.assertEqual(safe_cell(value), f"'{value}")

    def test_other_values_are_unchanged(self):
        for value, expected in [("Acme = good", "Acme = good"), ("", ""), (None, "")]:
            with self.subTest(value=value):
                self.assertEqual(safe_cell(value), expected)


class ExportTests(JobsTestCase):
    def export(self, **params):
        response = self.client.get("/api/applications/export", params)
        self.assertEqual(response.status_code, 200)
        self.content = b"".join(response.streaming_content)
        self.response = response
        return list(csv.DictReader(io.StringIO(self.content.decode("utf-8-sig"))))

    def test_file_format(self):
        self.add("Café ☕")
        [row] = self.export()
        self.assertEqual(list(row), COLUMNS)
        self.assertEqual(row["company"], "Café ☕")
        self.assertTrue(self.content.startswith(b"\xef\xbb\xbf"))
        self.assertTrue(self.response.streaming)
        self.assertEqual(self.response["Content-Type"], "text/csv; charset=utf-8")
        self.assertEqual(
            self.response["Content-Disposition"], 'attachment; filename="applications.csv"'
        )

    def test_row_values(self):
        application = self.add(
            "Acme",
            "Engineer",
            work_mode="on_site",
            status="in_process",
            deadline=date(2030, 2, 28),
            notes='line 1\nline "2", end',
            source_text="the secret pasted post",
        )
        self.add_round(
            application, "HR", date=date(2030, 1, 15), time=time(14, 30), result="scheduled"
        )
        self.add_round(application, "Technical", date=date(2030, 1, 20))
        self.add_round(application, "Final")
        [row] = self.export()
        self.assertEqual((row["work_mode"], row["status"]), ("On-site", "In process"))
        self.assertEqual((row["deadline"], row["applied_on"]), ("2030-02-28", ""))
        self.assertEqual(row["notes"], 'line 1\nline "2", end')
        self.assertEqual(
            row["rounds"],
            "HR (Scheduled, 2030-01-15 14:30) | Technical (Not scheduled, 2030-01-20) | "
            "Final (Not scheduled)",
        )
        self.assertNotIn(b"secret pasted post", self.content)

    def test_every_column_is_formula_safe(self):
        application = self.add("=cmd()", "@role", phone="+91 98765 43210", notes="-1")
        self.add_round(application, "=HYPERLINK()")
        [row] = self.export()
        for name in ["company", "role", "phone", "notes", "rounds"]:
            with self.subTest(column=name):
                self.assertTrue(row[name].startswith("'"))

    def test_only_my_data(self):
        self.add("Acme")
        self.add("Secret Corp", user=self.other_user)
        self.assertEqual([row["company"] for row in self.export()], ["Acme"])
        self.assertEqual(self.export(search="Secret"), [])

    def test_filters_apply(self):
        self.add("Acme", "one", status="applied")
        self.add("Acme", "two", status="offer")
        self.add("Globex", "three", status="applied")
        rows = self.export(search="acme", status="applied")
        self.assertEqual([row["role"] for row in rows], ["one"])
        self.assertEqual(
            self.client.get("/api/applications/export", {"status": "nope"}).status_code, 400
        )

    def test_all_pages_are_included_without_extra_queries(self):
        for number in range(25):
            self.add_round(self.add(role=f"role {number}"))
        with self.assertNumQueries(2):  # applications with companies, rounds
            self.assertEqual(len(self.export()), 25)
