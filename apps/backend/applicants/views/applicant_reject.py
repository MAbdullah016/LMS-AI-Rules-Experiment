from rest_framework.response import Response
from rest_framework.views import APIView

from applicants.domain.application.usecases.reject_application import (
    RejectApplicationUseCase,
)
from applicants.serializers.applicant import ApplicantResponseSerializer
from common.manager_permission.permissions import IsAuthenticated, IsSuperUser
from repo_configuration.config import ConfigurationRepository


class RejectApplicantView(APIView):
    permission_classes = [IsSuperUser, IsAuthenticated]
    http_method_names = ["post", "head", "options"]

    def post(self, request, applicant_id):
        result = RejectApplicationUseCase(
            ConfigurationRepository.applicant_repository(),
        ).reject_application(
            applicant_id,
            request.data.get("reason"),
        )

        return Response(ApplicantResponseSerializer(result).data)