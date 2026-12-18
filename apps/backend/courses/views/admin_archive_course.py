from rest_framework.response import Response
from rest_framework.views import APIView

from common.manager_permission.permissions import IsAuthenticated, IsSuperUser
from courses.domain.application.usecases.archive_course import ArchiveCourseUseCase
from courses.serializers.course import AdminCourseResponseSerializer
from repo_configuration.config import ConfigurationRepository


class AdminArchiveCourseView(APIView):
    permission_classes = [IsSuperUser, IsAuthenticated]
    http_method_names = ["post", "head", "options"]

    def post(self, request, course_id):
        course = ArchiveCourseUseCase(
            ConfigurationRepository.course_repository(),
        ).archive_course(course_id)

        return Response(AdminCourseResponseSerializer(course).data)