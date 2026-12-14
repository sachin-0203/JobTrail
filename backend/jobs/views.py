from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .pagination import ApplicationPagination
from .serializers import (
    ApplicationInputSerializer,
    ApplicationListQuerySerializer,
    ApplicationSerializer,
    CompanySerializer,
)


class ApplicationListView(APIView):
    def get(self, request):
        query = ApplicationListQuerySerializer(data=request.query_params)
        query.is_valid(raise_exception=True)
        applications = services.list_applications(request.user, **query.validated_data)

        paginator = ApplicationPagination()
        page = paginator.paginate_queryset(applications, request, view=self)
        return paginator.get_paginated_response(ApplicationSerializer(page, many=True).data)

    def post(self, request):
        serializer = ApplicationInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        application, existing_id = services.create_application(
            request.user, serializer.validated_data
        )
        return Response(
            {
                **ApplicationSerializer(application).data,
                "possible_duplicate": existing_id is not None,
                "existing_application_id": existing_id,
            },
            status=status.HTTP_201_CREATED,
        )


class ApplicationDetailView(APIView):
    def get_application(self):
        # Another user's application is a 404, the same as one that does not exist.
        return get_object_or_404(
            services.user_applications(self.request.user), pk=self.kwargs["pk"]
        )

    def get(self, request, pk):
        return Response(ApplicationSerializer(self.get_application()).data)

    def patch(self, request, pk):
        application = self.get_application()
        serializer = ApplicationInputSerializer(application, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        application = services.update_application(application, serializer.validated_data)
        return Response(ApplicationSerializer(application).data)

    def delete(self, request, pk):
        self.get_application().delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class CompanyListView(APIView):
    def get(self, request):
        companies = services.list_companies(request.user)
        return Response(CompanySerializer(companies, many=True).data)
