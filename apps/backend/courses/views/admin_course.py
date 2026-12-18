from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from common.manager_permission.permissions import IsAuthenticated, IsSuperUser
from common.pagination.pagination_response import paginated_list_response
from courses.domain.application.interfaces.course_data import CourseDataInterface
from courses.domain.application.usecases.create_course import CreateCourseUseCase
from courses.domain.application.usecases.get_course import GetCourseUseCase
from courses.domain.application.usecases.put_course import PutCourseUseCase
from courses.serializers.course import AdminCourseResponseSerializer
from repo_configuration.config import ConfigurationRepository


class AdminCourseView(APIView):
    permission_classes = [IsSuperUser, IsAuthenticated]
    http_method_names = ["get", "post", "put", "head", "options"]

    def get(self, request, course_id=None):
        use_case = GetCourseUseCase(
            ConfigurationRepository.course_repository(),
        )

        if course_id is not None:
            course = use_case.get_course_by_id_for_admin(course_id)
            return Response(AdminCourseResponseSerializer(course).data)

        return paginated_list_response(
            request,
            use_case.get_admin_courses_page,
            AdminCourseResponseSerializer,
        )

    def post(self, request):
        course_data = CourseDataInterface(
            title=request.data.get("title"),
            vendor_name=request.data.get("vendor_name"),
            vue_exam_number=request.data.get("vue_exam_number"),
            passing_grade_label=request.data.get("passing_grade_label"),
            description=request.data.get("description"),
            sort_order=request.data.get("sort_order"),
            status=request.data.get("status"),
            slug=request.data.get("slug"),
        )

        course = CreateCourseUseCase(
            ConfigurationRepository.course_repository(),
        ).create_course(course_data)

        return Response(
            AdminCourseResponseSerializer(course).data,
            status=status.HTTP_201_CREATED,
        )

    def put(self, request, course_id):
        course_data = CourseDataInterface(
            id=course_id,
            title=request.data.get("title"),
            vendor_name=request.data.get("vendor_name"),
            vue_exam_number=request.data.get("vue_exam_number"),
            passing_grade_label=request.data.get("passing_grade_label"),
            description=request.data.get("description"),
            sort_order=request.data.get("sort_order"),
            status=request.data.get("status"),
            slug=request.data.get("slug"),
        )

        course = PutCourseUseCase(
            ConfigurationRepository.course_repository(),
        ).put_course(course_data)

        return Response(AdminCourseResponseSerializer(course).data)