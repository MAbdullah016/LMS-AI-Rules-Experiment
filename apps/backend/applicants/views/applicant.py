from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from applicants.domain.application.interfaces.applicant_data import (
    ApplicantDataInterface,
)
from applicants.domain.application.interfaces.register_applicant_data import (
    RegisterApplicantDataInterface,
)
from applicants.domain.application.usecases.create_applicant import (
    CreateApplicantUseCase,
)
from applicants.domain.application.usecases.get_applicant import GetApplicantUseCase
from applicants.domain.application.usecases.register_applicant import (
    RegisterApplicantUseCase,
)
from applicants.domain.application.usecases.update_applicant import (
    UpdateApplicantUseCase,
)
from applicants.infrastructure.auth.applicant_tokens import issue_applicant_token_pair
from applicants.serializers.applicant import (
    ApplicantResponseSerializer,
    RegisterApplicantResponseSerializer,
)
from common.manager_permission.permissions import (
    AllowAny,
    IsAuthenticated,
    IsSuperUser,
)
from common.pagination.pagination_response import paginated_list_response
from repo_configuration.config import ConfigurationRepository


class ApplicantView(APIView):

    permission_classes = [IsSuperUser, IsAuthenticated]

    def get_permissions(self):
        if self.request.method == "POST":
            return [AllowAny()]
        return [IsSuperUser(), IsAuthenticated()]

    def get(self, request, applicant_id=None, user_id=None):
        use_case = GetApplicantUseCase(
            ConfigurationRepository.applicant_repository(),
        )

        if applicant_id is not None:
            applicant = use_case.get_applicant(applicant_id)
            return Response(ApplicantResponseSerializer(applicant).data)

        if user_id is not None:
            applicant = use_case.get_applicant_by_user_id(user_id)
            return Response(ApplicantResponseSerializer(applicant).data)

        status_filter = request.query_params.get("status")

        def fetch_page(limit, offset):
            return use_case.get_applicants_page(
                limit,
                offset,
                application_status=status_filter,
            )

        return paginated_list_response(
            request,
            fetch_page,
            ApplicantResponseSerializer,
        )

    def post(self, request):
        user_id = request.data.get("user_id")
        is_admin_create = (
            user_id is not None
            and getattr(request.user, "is_authenticated", False)
            and getattr(request.user, "is_superuser", False)
        )

        if is_admin_create:
            applicant_data = ApplicantDataInterface(
                user_id=user_id,
                name=request.data.get("name"),
                email=request.data.get("email"),
                mobile=request.data.get("mobile"),
                cnic=request.data.get("cnic"),
                province=request.data.get("province"),
                gender=request.data.get("gender"),
                is_person_with_disability=request.data.get(
                    "is_person_with_disability",
                ),
                segment=request.data.get("segment"),
                heard_about=request.data.get("heard_about"),
                application_status=request.data.get("application_status"),
            )

            result = CreateApplicantUseCase(
                ConfigurationRepository.applicant_repository(),
                ConfigurationRepository.user_repository(),
            ).create_applicant(applicant_data)

            return Response(
                ApplicantResponseSerializer(result).data,
                status=status.HTTP_201_CREATED,
            )

        register_data = RegisterApplicantDataInterface(
            name=request.data.get("name"),
            cnic=request.data.get("cnic"),
            email=request.data.get("email"),
            mobile=request.data.get("mobile"),
            province=request.data.get("province"),
            gender=request.data.get("gender"),
            disability=request.data.get("disability"),
            segment=request.data.get("segment"),
            heard_about=request.data.get("heard_about"),
            course_id=request.data.get("course_id"),
        )

        result = RegisterApplicantUseCase(
            ConfigurationRepository.applicant_repository(),
            ConfigurationRepository.course_repository(),
        ).register_applicant(register_data)

        tokens = issue_applicant_token_pair(result.applicant_id)
        payload = {
            "applicant_id": result.applicant_id,
            "status": result.status,
            "course_id": result.course_id,
            **tokens,
        }

        return Response(
            RegisterApplicantResponseSerializer(payload).data,
            status=status.HTTP_201_CREATED,
        )

    def put(self, request, applicant_id):
        applicant_data = ApplicantDataInterface(
            id=applicant_id,
            user_id=request.data.get("user_id"),
            name=request.data.get("name"),
            email=request.data.get("email"),
            mobile=request.data.get("mobile"),
            cnic=request.data.get("cnic"),
            province=request.data.get("province"),
            gender=request.data.get("gender"),
            is_person_with_disability=request.data.get(
                "is_person_with_disability",
            ),
            segment=request.data.get("segment"),
            heard_about=request.data.get("heard_about"),
            application_status=request.data.get("application_status"),
        )

        result = UpdateApplicantUseCase(
            ConfigurationRepository.applicant_repository(),
            ConfigurationRepository.user_repository(),
        ).update_applicant(applicant_data)

        return Response(ApplicantResponseSerializer(result).data)
