from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .pagination import ApplicationPagination
from .serializers import (
    ApplicationDetailSerializer,
    ApplicationInputSerializer,
    ApplicationListQuerySerializer,
    ApplicationListSerializer,
    CompanySerializer,
    ReorderSerializer,
    RoundSerializer,
    UpcomingRoundSerializer,
)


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
        serializer = ApplicationInputSerializer(data=request.data)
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
        return Response(services.get_dashboard_summary(request.user))
