from rest_framework.response import Response
from rest_framework.views import APIView

from applicants.domain.application.usecases.approve_application import (
    ApproveApplicationUseCase,
)
from applicants.serializers.applicant import ApplicantResponseSerializer
from common.manager_permission.permissions import IsAuthenticated, IsSuperUser
from repo_configuration.config import ConfigurationRepository


class ApproveApplicantView(APIView):
    permission_classes = [IsSuperUser, IsAuthenticated]
    http_method_names = ["post", "head", "options"]

    def post(self, request, applicant_id):
        result = ApproveApplicationUseCase(
            ConfigurationRepository.applicant_repository(),
        ).approve_application(applicant_id)

        return Response(ApplicantResponseSerializer(result).data)