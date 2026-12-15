from .base import JobsTestCase, freeze_today


class UpcomingRoundsTests(JobsTestCase):
    def setUp(self):
        super().setUp()
        patcher = freeze_today()  # today is 2030-01-10
        patcher.start()
        self.addCleanup(patcher.stop)

    def upcoming(self):
        response = self.client.get("/api/rounds/upcoming")
        self.assertEqual(response.status_code, 200)
        return response.data

    def names(self):
        return [round["name"] for round in self.upcoming()]

    def test_item_includes_the_application(self):
        application = self.add("Acme", "Engineer")
        round = self.add_round(application, "HR", date="2030-01-11", result="scheduled")
        [item] = self.upcoming()
        self.assertEqual(item["id"], round.id)
        self.assertEqual(item["date"], "2030-01-11")
        self.assertEqual(item["application_id"], application.id)
        self.assertEqual((item["company_name"], item["role"]), ("Acme", "Engineer"))

    def test_past_dates_are_excluded_using_indian_time(self):
        application = self.add()
        for day in ["09", "10", "11"]:
            self.add_round(application, day, date=f"2030-01-{day}", result="scheduled")
        self.add_round(application, "no date", result="scheduled")
        self.assertEqual(self.names(), ["10", "11"])

    def test_only_scheduled_rounds_are_included(self):
        application = self.add()
        for result in ["not_scheduled", "scheduled", "waiting", "cleared", "not_cleared"]:
            self.add_round(application, result, date="2030-01-11", result=result)
        self.assertEqual(self.names(), ["scheduled"])

    def test_rejected_and_withdrawn_applications_are_excluded(self):
        for status in ["applied", "rejected", "withdrawn", "offer"]:
            application = self.add(role=status, status=status)
            self.add_round(application, status, date="2030-01-11", result="scheduled")
        self.assertEqual(self.names(), ["applied", "offer"])

    def test_soonest_first_and_no_time_last_on_its_day(self):
        application = self.add()
        for name, date, time in [
            ("later day", "2030-01-12", "08:00"),
            ("no time", "2030-01-11", None),
            ("afternoon", "2030-01-11", "15:00"),
            ("morning", "2030-01-11", "09:00"),
        ]:
            self.add_round(application, name, date=date, time=time, result="scheduled")
        self.assertEqual(self.names(), ["morning", "afternoon", "no time", "later day"])

    def test_limit_is_ten(self):
        application = self.add()
        for day in range(22, 10, -1):  # 12 rounds, latest added first
            self.add_round(application, str(day), date=f"2030-01-{day}", result="scheduled")
        self.assertEqual(self.names(), [str(day) for day in range(11, 21)])


class SummaryTests(JobsTestCase):
    def summary(self):
        response = self.client.get("/api/dashboard/summary")
        self.assertEqual(response.status_code, 200)
        return response.data

    def test_every_status_is_counted(self):
        for status in ["applied", "applied", "offer"]:
            self.add(status=status)
        self.assertEqual(
            self.summary(),
            {
                "total": 3,
                "by_status": {
                    "saved": 0,
                    "applied": 2,
                    "in_process": 0,
                    "offer": 1,
                    "rejected": 0,
                    "withdrawn": 0,
                    "no_response": 0,
                },
                "deadlines_soon": [],
            },
        )

    def test_no_applications(self):
        summary = self.summary()
        self.assertEqual(summary["total"], 0)
        self.assertEqual(set(summary["by_status"].values()), {0})


class DeadlinesSoonTests(JobsTestCase):
    def setUp(self):
        super().setUp()
        patcher = freeze_today()  # today is 2030-01-10
        patcher.start()
        self.addCleanup(patcher.stop)

    def deadlines(self):
        return self.client.get("/api/dashboard/summary").data["deadlines_soon"]

    def roles(self):
        return [item["role"] for item in self.deadlines()]

    def test_item(self):
        application = self.add("Acme", "Engineer", deadline="2030-01-12", status="applied")
        self.assertEqual(
            self.deadlines(),
            [
                {
                    "id": application.id,
                    "company_name": "Acme",
                    "role": "Engineer",
                    "deadline": "2030-01-12",
                    "status": "applied",
                }
            ],
        )

    def test_only_the_next_seven_days_soonest_first(self):
        for day in ["17", "18", "09", "10", "12"]:
            self.add(role=day, deadline=f"2030-01-{day}")
        self.add(role="none")
        self.assertEqual(self.roles(), ["10", "12", "17"])

    def test_closed_applications_are_excluded(self):
        for status in ["saved", "rejected", "withdrawn", "offer"]:
            self.add(role=status, deadline="2030-01-11", status=status)
        self.assertEqual(self.roles(), ["saved", "offer"])

    def test_limit_is_ten(self):
        for number in range(12):
            self.add(role=str(number), deadline="2030-01-11")
        self.assertEqual(len(self.roles()), 10)

    def test_other_users_deadlines_are_hidden(self):
        self.add(deadline="2030-01-11", user=self.other_user)
        self.assertEqual(self.deadlines(), [])
