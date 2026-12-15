from django.urls import include, path

from .health import health

urlpatterns = [
    path("api/health", health, name="health"),
    path("api/auth/", include("accounts.urls")),
    path("api/", include("jobs.urls")),
]
