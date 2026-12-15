from django.conf import settings
from django.db import models
from django.db.models.functions import Lower


class Company(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="companies"
    )
    name = models.CharField(max_length=200)
    website = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "companies"
        constraints = [
            models.UniqueConstraint(Lower("name"), "user", name="unique_company_per_user"),
        ]

    def __str__(self):
        return self.name


class Application(models.Model):
    class WorkMode(models.TextChoices):
        REMOTE = "remote", "Remote"
        HYBRID = "hybrid", "Hybrid"
        ON_SITE = "on_site", "On-site"

    class Status(models.TextChoices):
        SAVED = "saved", "Saved"
        APPLIED = "applied", "Applied"
        IN_PROCESS = "in_process", "In process"
        OFFER = "offer", "Offer"
        REJECTED = "rejected", "Rejected"
        WITHDRAWN = "withdrawn", "Withdrawn"
        NO_RESPONSE = "no_response", "No response"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="applications"
    )
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="applications")
    role = models.CharField(max_length=200)
    contact_name = models.CharField(max_length=150, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    location = models.CharField(max_length=200, blank=True)
    work_mode = models.CharField(max_length=20, choices=WorkMode, blank=True)
    experience = models.CharField(max_length=200, blank=True)
    salary = models.CharField(max_length=200, blank=True)
    skills = models.TextField(blank=True)
    link = models.URLField(max_length=2000, blank=True)
    deadline = models.DateField(null=True, blank=True)
    applied_on = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status, default=Status.SAVED)
    notes = models.TextField(blank=True)
    source_text = models.TextField(blank=True)  # The pasted job post, if there was one.
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["user", "status"], name="application_user_status"),
            models.Index(fields=["user", "company"], name="application_user_company"),
        ]

    def __str__(self):
        return f"{self.role} at {self.company}"


class Round(models.Model):
    class Result(models.TextChoices):
        NOT_SCHEDULED = "not_scheduled", "Not scheduled"
        SCHEDULED = "scheduled", "Scheduled"
        WAITING = "waiting", "Waiting"
        CLEARED = "cleared", "Cleared"
        NOT_CLEARED = "not_cleared", "Not cleared"

    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="rounds")
    order = models.PositiveIntegerField()
    name = models.CharField(max_length=200)
    date = models.DateField(null=True, blank=True)
    time = models.TimeField(null=True, blank=True)
    result = models.CharField(max_length=20, choices=Result, default=Result.NOT_SCHEDULED)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "id"]
        indexes = [models.Index(fields=["application", "order"], name="round_application_order")]

    def __str__(self):
        return f"{self.name} ({self.application})"


class ExtractionUsage(models.Model):
    """How many AI extractions a user ran on one day. Holds no job post content."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="extraction_usage"
    )
    date = models.DateField()
    count = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "date"], name="unique_usage_per_user_and_day"),
        ]

    def __str__(self):
        return f"{self.user_id} on {self.date}: {self.count}"
