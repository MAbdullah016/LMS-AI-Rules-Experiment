from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from repo_configuration.config import ConfigurationRepository

from activity.domain.application.usecases.get_activity import GetActivityUseCase
from activity.serializers.activity import ActivityResponseSerializer
from common.manager_permission.permissions import IsAuthenticated


class ActivityView(APIView):
    """
    GET /api/v1/activity/
    GET /api/v1/activity/<activity_id>/
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, activity_id=None):
        use_case = GetActivityUseCase(ConfigurationRepository.activity_repository())

        if activity_id is not None:
            record = use_case.execute(activity_id=activity_id)
            serializer = ActivityResponseSerializer(record).data

        else:
            records = use_case.execute(
                actor_id=request.query_params.get("actor_id"),
                action=request.query_params.get("action"),
                module=request.query_params.get("module"),
            )

            serializer = ActivityResponseSerializer(records, many=True).data

        return Response(serializer, status=status.HTTP_200_OK)