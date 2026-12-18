from rest_framework import status
from common.manager_permission.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from repo_configuration.config import ConfigurationRepository

from users.models.user import User as UserModel
from users.infrastructure.error_list.user_error_list import UserErrorList

from common.exceptions.validation_error import ValidationError

from user_authentication.domain.application.interfaces.user_authentication_data import UserAuthenticationDataInterface
from user_authentication.domain.application.usecases.authenticate_user import AuthenticateUserUseCase
from user_authentication.serializers.user_authentication import (
    LoginRequestSerializer,
    LoginResponseSerializer,
    RefreshResponseSerializer,
)


class LoginView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        authentication_data = UserAuthenticationDataInterface(
            identifier=serializer.validated_data.get("identifier"),
            password=serializer.validated_data.get("password"),
        )

        user = AuthenticateUserUseCase(
            ConfigurationRepository.user_repository(),
            ConfigurationRepository.authentication_repository(),
        ).authenticate_user(authentication_data)

        if user.role_id != 1:
            ValidationError.raise_error(UserErrorList.UNAUTHORIZED_ROLE)

        model_instance = UserModel.objects.get(pk=user.id)
        refresh = RefreshToken.for_user(model_instance)

        response_data = {
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "expires_in": int(refresh.access_token.lifetime.total_seconds()),
            "user": {
                "user_id": user.id,
                "name": user.name,
                "role": model_instance.role.code,
                "is_superuser": model_instance.is_superuser,
            },
        }

        response_serializer = LoginResponseSerializer(data=response_data)
        response_serializer.is_valid(raise_exception=True)

        return Response(response_serializer.data, status=status.HTTP_200_OK)


class RefreshView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):
        refresh_token = request.data.get("refresh")

        if not refresh_token:
            ValidationError.raise_error(UserErrorList.REFRESH_TOKEN_REQUIRED)

        try:
            refresh = RefreshToken(refresh_token)
        except TokenError:
            ValidationError.raise_error(UserErrorList.INVALID_REFRESH_TOKEN)

        response_data = {
            "access": str(refresh.access_token),
            "expires_in": int(refresh.access_token.lifetime.total_seconds()),
        }

        response_serializer = RefreshResponseSerializer(data=response_data)
        response_serializer.is_valid(raise_exception=True)

        return Response(response_serializer.data,status=status.HTTP_200_OK)


class LogoutView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):
        refresh_token = request.data.get("refresh")

        if not refresh_token:
            ValidationError.raise_error(UserErrorList.REFRESH_TOKEN_REQUIRED)

        try:
            refresh = RefreshToken(refresh_token)
            refresh.blacklist()
        except TokenError:
            ValidationError.raise_error(UserErrorList.INVALID_REFRESH_TOKEN)

        return Response(
            {
                "message": UserErrorList.LOGOUT_SUCCESS,
            },
            status=status.HTTP_200_OK,
        )