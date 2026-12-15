from django.http import StreamingHttpResponse
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.exceptions import Throttled, ValidationError
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from . import services
from .pagination import ApplicationPagination
from .serializers import (
    ApplicationCreateSerializer,
    ApplicationDetailSerializer,
    ApplicationInputSerializer,
    ApplicationListQuerySerializer,
    ApplicationListSerializer,
    CompanySerializer,
    DashboardSummarySerializer,
    ExtractSerializer,
    ReorderSerializer,
    RoundSerializer,
    UpcomingRoundSerializer,
)
from .services.export import stream_csv
from .services.extraction import extract_job
from .services.usage import count_extraction
from .uploads import MAX_IMAGE_BYTES, InMemoryUploadHandler


def get_user_application(user, pk):
    # Another user's application is a 404, the same as one that does not exist.
    return get_object_or_404(services.user_applications(user), pk=pk)


def get_user_round(user, pk):
    return get_object_or_404(services.user_rounds(user), pk=pk)


class ApplicationListView(APIView):
    def get(self, request):
        query = ApplicationListQuerySerializer(data=request.query_params)
        query.is_valid(raise_exception=True)
        applications = services.list_applications(request.user, **query.validated_data)

        paginator = ApplicationPagination()
        page = paginator.paginate_queryset(applications, request, view=self)
        return paginator.get_paginated_response(ApplicationListSerializer(page, many=True).data)

    def post(self, request):
        serializer = ApplicationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        application, existing_id = services.create_application(
            request.user, serializer.validated_data
        )
        return Response(
            {
                **ApplicationDetailSerializer(application).data,
                "possible_duplicate": existing_id is not None,
                "existing_application_id": existing_id,
            },
            status=status.HTTP_201_CREATED,
        )


class ApplicationExportView(APIView):
    """Downloads the list as CSV, with the same filters as the list itself."""

    def get(self, request):
        query = ApplicationListQuerySerializer(data=request.query_params)
        query.is_valid(raise_exception=True)
        applications = services.list_applications(request.user, **query.validated_data)
        return StreamingHttpResponse(
            stream_csv(applications),
            content_type="text/csv; charset=utf-8",
            headers={
                "Content-Disposition": 'attachment; filename="applications.csv"',
                "Cache-Control": "no-store",
            },
        )


class ApplicationDetailView(APIView):
    def get(self, request, pk):
        return Response(ApplicationDetailSerializer(get_user_application(request.user, pk)).data)

    def patch(self, request, pk):
        application = get_user_application(request.user, pk)
        serializer = ApplicationInputSerializer(application, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        application = services.update_application(application, serializer.validated_data)
        return Response(ApplicationDetailSerializer(application).data)

    def delete(self, request, pk):
        get_user_application(request.user, pk).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class CompanyListView(APIView):
    def get(self, request):
        companies = services.list_companies(request.user)
        return Response(CompanySerializer(companies, many=True).data)


class RoundListView(APIView):
    def post(self, request, pk):
        application = get_user_application(request.user, pk)
        serializer = RoundSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        round = services.add_round(application, serializer.validated_data)
        return Response(RoundSerializer(round).data, status=status.HTTP_201_CREATED)


class RoundDetailView(APIView):
    def patch(self, request, pk):
        round = get_user_round(request.user, pk)
        serializer = RoundSerializer(round, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        round = services.update_round(round, serializer.validated_data)
        return Response(RoundSerializer(round).data)

    def delete(self, request, pk):
        get_user_round(request.user, pk).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class RoundReorderView(APIView):
    def post(self, request, pk):
        application = get_user_application(request.user, pk)
        serializer = ReorderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        rounds = services.reorder_rounds(application, serializer.validated_data["round_ids"])
        return Response(RoundSerializer(rounds, many=True).data)


class TypicalRoundsView(APIView):
    def post(self, request, pk):
        rounds = services.add_typical_rounds(get_user_application(request.user, pk))
        return Response(RoundSerializer(rounds, many=True).data)


class UpcomingRoundsView(APIView):
    def get(self, request):
        rounds = services.list_upcoming_rounds(request.user)
        return Response(UpcomingRoundSerializer(rounds, many=True).data)


class DashboardSummaryView(APIView):
    def get(self, request):
        summary = services.get_dashboard_summary(request.user)
        return Response(DashboardSummarySerializer(summary).data)


class ExtractView(APIView):
    """Suggests application fields from a job post. Saves nothing."""

    parser_classes = [MultiPartParser]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "extract"

    def throttled(self, request, wait):
        raise Throttled(wait=wait, detail="You have reached the hourly extraction limit.")

    def post(self, request):
        # Both checks must come before request.data, which reads the upload.
        content_length = int(request.META.get("CONTENT_LENGTH") or 0)
        if content_length > MAX_IMAGE_BYTES + 1024 * 1024:  # room for the text
            raise ValidationError({"image": ["The image is too large. The limit is 5 MB."]})
        request._request.upload_handlers = [InMemoryUploadHandler(request._request)]

        serializer = ExtractSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        text = serializer.validated_data.get("text")
        image = serializer.validated_data.get("image")
        count_extraction(request.user)
        return Response(
            extract_job(
                text=text,
                image=image.read() if image else None,
                image_mime=serializer.image_mime if image else None,
            )
        )
