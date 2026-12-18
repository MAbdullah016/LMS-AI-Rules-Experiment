from rest_framework.response import Response
from rest_framework.views import APIView

from common.manager_permission.permissions import AllowAny
from common.pagination.pagination_response import paginated_list_response
from courses.domain.application.usecases.get_course import GetCourseUseCase
from courses.serializers.course import CourseResponseSerializer
from repo_configuration.config import ConfigurationRepository


class PublishedCatalogCourseView(APIView):
    permission_classes = [AllowAny]
    http_method_names = ["get", "head", "options"]

    def get(self, request, course_id=None):
        use_case = GetCourseUseCase(
            ConfigurationRepository.course_repository(),
        )

        if course_id is not None:
            course = use_case.get_published_course_by_id(course_id)
            return Response(CourseResponseSerializer(course).data)

        return paginated_list_response(
            request,
            use_case.get_published_courses_page,
            CourseResponseSerializer,
        )