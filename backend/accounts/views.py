from django.conf import settings
from django.contrib.auth import authenticate
from rest_framework import status
from rest_framework.exceptions import Throttled
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError

from . import services
from .serializers import (
    ChangePasswordSerializer,
    DeleteAccountSerializer,
    LoginSerializer,
    RegisterSerializer,
    UserSerializer,
)
from .throttles import LoginRateThrottle, PasswordCheckThrottle


def set_refresh_cookie(response, refresh_token):
    response.set_cookie(
        settings.REFRESH_COOKIE_NAME,
        str(refresh_token),
        max_age=int(refresh_token.lifetime.total_seconds()),
        path=settings.REFRESH_COOKIE_PATH,
        secure=settings.REFRESH_COOKIE_SECURE,
        httponly=True,
        samesite="Strict",
    )


def clear_refresh_cookie(response):
    response.delete_cookie(
        settings.REFRESH_COOKIE_NAME,
        path=settings.REFRESH_COOKIE_PATH,
        samesite="Strict",
    )


def session_response(user, status_code):
    refresh_token = services.create_refresh_token(user)
    response = Response(
        {"access": str(refresh_token.access_token), "user": UserSerializer(user).data},
        status=status_code,
    )
    set_refresh_cookie(response, refresh_token)
    return response


class PublicAPIView(APIView):
    """No access token needed. An expired one in the header is ignored."""

    authentication_classes = []
    permission_classes = [AllowAny]


class RegisterView(PublicAPIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = services.register_user(**serializer.validated_data)
        return session_response(user, status.HTTP_201_CREATED)


class LoginView(PublicAPIView):
    throttle_classes = [LoginRateThrottle]

    def throttled(self, request, wait):
        raise Throttled(wait=wait, detail="Too many login attempts.")

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(request, **serializer.validated_data)
        if user is None:
            return Response(
                {"detail": "Incorrect email or password."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        return session_response(user, status.HTTP_200_OK)


class RefreshView(PublicAPIView):
    def post(self, request):
        raw_token = request.COOKIES.get(settings.REFRESH_COOKIE_NAME, "")
        try:
            refresh_token = services.rotate_refresh_token(raw_token)
        except TokenError:
            return Response(
                {"detail": "Your session has ended. Please log in again."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        response = Response({"access": str(refresh_token.access_token)})
        set_refresh_cookie(response, refresh_token)
        return response


class LogoutView(PublicAPIView):
    def post(self, request):
        services.revoke_refresh_token(request.COOKIES.get(settings.REFRESH_COOKIE_NAME, ""))
        response = Response(status=status.HTTP_204_NO_CONTENT)
        clear_refresh_cookie(response)
        return response


class MeView(APIView):
    def get_throttles(self):
        # Only deleting the account checks a password.
        return [PasswordCheckThrottle()] if self.request.method == "DELETE" else []

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def delete(self, request):
        serializer = DeleteAccountSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        services.delete_account(request.user)
        response = Response(status=status.HTTP_204_NO_CONTENT)
        clear_refresh_cookie(response)
        return response


class ChangePasswordView(APIView):
    """Ends every session, then starts a new one so this device stays logged in."""

    throttle_classes = [PasswordCheckThrottle]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        services.change_password(request.user, serializer.validated_data["new_password"])
        return session_response(request.user, status.HTTP_200_OK)
