from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from common.manager_permission.permissions import AllowAny
from common.exceptions.validation_error import ValidationError
from repo_configuration.config import ConfigurationRepository
from activity.activity_manager.activity_coordinator import ActivityCoordinator
from users.infrastructure.error_list.user_error_list import UserErrorList
from user_authentication.domain.application.usecases.logout_user import LogoutUserUseCase
from user_authentication.domain.application.interfaces.user_authentication_data import UserAuthenticationDataInterface
from user_authentication.domain.application.usecases.login_user import LoginUserUseCase
from user_authentication.domain.application.usecases.create_password import CreatePasswordUseCase
from user_authentication.domain.application.usecases.forgot_password import ForgotPasswordUseCase
from user_authentication.domain.application.usecases.reset_password import ResetPasswordUseCase
from user_authentication.domain.application.usecases.refresh_access_token import RefreshAccessTokenUseCase
from user_authentication.serializers.user_authentication import *

class LoginView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        authentication_data = UserAuthenticationDataInterface(
            identifier=request.data.get("identifier"),
            password=request.data.get("password"),
        )

        login_data, user = LoginUserUseCase(
            ConfigurationRepository.user_repository(),
            ConfigurationRepository.user_authentication_repository(),
            ConfigurationRepository.role_repository(),
        ).login(authentication_data)

        response_data = {
            "access": login_data.access,
            "refresh": login_data.refresh,
            "expires_in": login_data.expires_in,
            "user": {
                "user_id": login_data.user_id,
                "name": login_data.name,
                "role": login_data.role,
                "is_superuser": login_data.is_superuser,
            },
        }

        response_serializer = LoginResponseSerializer(response_data).data

        ActivityCoordinator().track_activity(request, user)

        return Response(
            response_serializer,
            status=status.HTTP_200_OK,
        )


class RefreshView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        refresh_token = request.data.get("refresh")

        if not refresh_token:
            ValidationError.raise_error(UserErrorList.REFRESH_TOKEN_REQUIRED)

        token_data = RefreshAccessTokenUseCase(
            ConfigurationRepository.user_authentication_repository()
        ).refresh_access_token(refresh_token)

        if token_data is None:
            ValidationError.raise_error(UserErrorList.INVALID_REFRESH_TOKEN)

        response_serializer = RefreshResponseSerializer(token_data).data

        return Response(response_serializer, status=status.HTTP_200_OK)


class LogoutView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        refresh_token = request.data.get("refresh")

        message_data, user = LogoutUserUseCase(
            ConfigurationRepository.user_repository(),
            ConfigurationRepository.user_authentication_repository(),
        ).logout(refresh_token)

        if user:
            ActivityCoordinator().track_activity(request, user)

        response_serializer = MessageResponseSerializer(message_data).data

        return Response(
            response_serializer,
            status=status.HTTP_200_OK,
        )


class CreatePasswordView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        authentication_data = UserAuthenticationDataInterface(
            token=request.data.get("token"),
            password=request.data.get("password"),
            confirm_password=request.data.get("confirm_password"),
        )

        message_data, user = CreatePasswordUseCase(
            ConfigurationRepository.user_repository(),
            ConfigurationRepository.user_authentication_repository(),
        ).create_password(authentication_data)

        serializer = MessageResponseSerializer(message_data).data

        ActivityCoordinator().track_activity(request, user)

        return Response(serializer, status=status.HTTP_200_OK)


class ForgotPasswordView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        authentication_data = UserAuthenticationDataInterface(
            identifier=request.data.get("identifier"),
        )

        message_data = ForgotPasswordUseCase(
            ConfigurationRepository.user_repository(),
            ConfigurationRepository.user_authentication_repository(),
        ).forgot_password(authentication_data)

        serializer = MessageResponseSerializer(message_data).data

        return Response(serializer, status=status.HTTP_200_OK)


class ResetPasswordView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        authentication_data = UserAuthenticationDataInterface(
            token=request.data.get("token"),
            password=request.data.get("password"),
            confirm_password=request.data.get("confirm_password"),
        )

        message_data, user = ResetPasswordUseCase(
            ConfigurationRepository.user_authentication_repository()
        ).reset_password(authentication_data)

        serializer = MessageResponseSerializer(message_data).data

        ActivityCoordinator().track_activity(request, user)

        return Response(serializer, status=status.HTTP_200_OK)
