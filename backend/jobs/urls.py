from django.urls import path

from . import views

urlpatterns = [
    path("applications", views.ApplicationListView.as_view(), name="application-list"),
    path("applications/export", views.ApplicationExportView.as_view(), name="application-export"),
    path("applications/<int:pk>", views.ApplicationDetailView.as_view(), name="application-detail"),
    path("applications/<int:pk>/rounds", views.RoundListView.as_view(), name="round-list"),
    path(
        "applications/<int:pk>/rounds/reorder",
        views.RoundReorderView.as_view(),
        name="round-reorder",
    ),
    path(
        "applications/<int:pk>/rounds/typical",
        views.TypicalRoundsView.as_view(),
        name="round-typical",
    ),
    path("rounds/upcoming", views.UpcomingRoundsView.as_view(), name="round-upcoming"),
    path("rounds/<int:pk>", views.RoundDetailView.as_view(), name="round-detail"),
    path("dashboard/summary", views.DashboardSummaryView.as_view(), name="dashboard-summary"),
    path("extract", views.ExtractView.as_view(), name="extract"),
    path("companies", views.CompanyListView.as_view(), name="company-list"),
]
