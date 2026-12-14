from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from applicants.domain.application.interfaces.applicant_data import ApplicantDataInterface
from applicants.domain.application.usecases.create_applicant import CreateApplicantUseCase
from applicants.domain.application.usecases.get_applicant import GetApplicantUseCase
from applicants.domain.application.usecases.update_applicant import UpdateApplicantUseCase

from applicants.serializers.applicant import ApplicantResponseSerializer

from common.manager_permission.permissions import AllowAny
from common.pagination.pagination_response import paginated_list_response
from repo_configuration.config import ConfigurationRepository


class ApplicantView(APIView):

    permission_classes = [AllowAny]

    def get(self, request, applicant_id=None, user_id=None):

        use_case = GetApplicantUseCase(ConfigurationRepository.applicant_repository())

        if applicant_id is not None:
            applicant = use_case.get_applicant(applicant_id)
            return Response(ApplicantResponseSerializer(applicant).data)

        if user_id is not None:
            applicant = use_case.get_applicant_by_user_id(user_id)
            return Response(ApplicantResponseSerializer(applicant).data)

        return paginated_list_response(request, use_case.get_applicants_page, ApplicantResponseSerializer)

    def post(self, request):

        applicant_data = ApplicantDataInterface(
            user_id=request.data.get("user_id"),
            cnic=request.data.get("cnic"),
            province=request.data.get("province"),
            gender=request.data.get("gender"),
            is_person_with_disability=request.data.get("is_person_with_disability"),
            segment=request.data.get("segment"),
            heard_about=request.data.get("heard_about"),
            application_status=request.data.get("application_status")
        )

        result = CreateApplicantUseCase(
            ConfigurationRepository.applicant_repository(),
            ConfigurationRepository.user_repository(),
        ).create_applicant(applicant_data)

        return Response(ApplicantResponseSerializer(result).data, status=status.HTTP_201_CREATED)

    def put(self, request, applicant_id):

        applicant_data = ApplicantDataInterface(
            id=applicant_id,
            user_id=request.data.get("user_id"),
            cnic=request.data.get("cnic"),
            province=request.data.get("province"),
            gender=request.data.get("gender"),
            is_person_with_disability=request.data.get("is_person_with_disability"),
            segment=request.data.get("segment"),
            heard_about=request.data.get("heard_about"),
            application_status=request.data.get("application_status")
        )

        result = UpdateApplicantUseCase(
            ConfigurationRepository.applicant_repository(),
            ConfigurationRepository.user_repository(),
        ).update_applicant(applicant_data)

        return Response(ApplicantResponseSerializer(result).data)
