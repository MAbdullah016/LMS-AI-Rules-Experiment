
from rest_framework.views import APIView
from common.manager_permission.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status

from registration.domain.application.interfaces.registration_data import (
    RegistrationDataInterface,
)
from registration.domain.application.usecases.register_applicant import (
    RegisterApplicantUseCase,
)
from registration.serializers.registration import (
    RegistrationSerializer,
    RegistrationResponseSerializer,
)
from repo_configuration.config import ConfigurationRepository


class RegistrationView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        serializer = RegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        registration_data = RegistrationDataInterface(
            **serializer.validated_data
        )

        registration_result = RegisterApplicantUseCase(
            ConfigurationRepository.registration_repository()
        ).register_applicant(registration_data)

        response_serializer = RegistrationResponseSerializer(
            registration_result
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED,
        )
