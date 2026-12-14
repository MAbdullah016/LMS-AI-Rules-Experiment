
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from repo_configuration.config import ConfigurationRepository

from user_role.domain.application.usecases.get_user_role import (
    GetUserRoleUseCase,
)
from user_role.domain.application.usecases.delete_user_role import (
    DeleteUserRoleUseCase,
)
from user_role.domain.application.usecases.create_user_role import (
    CreateUserRoleUseCase,
)
from user_role.domain.application.usecases.put_user_role import (
    PutUserRoleUseCase,
)
from user_role.domain.application.interfaces.user_role_data import (
    UserRoleDataInterface,
)
from user_role.serializers.user_role import UserRoleResponseSerializer

from common.manager_permission.permissions import IsSuperUser
from activity.activity_manager.activity_coordinator import ActivityCoordinator


class UserRoleView(APIView):

    permission_classes = [IsSuperUser]

    def get(self, request):

        use_case = GetUserRoleUseCase(ConfigurationRepository.role_repository())

        roles = use_case.get_all_user_roles()

        serializer = UserRoleResponseSerializer(roles, many=True).data

        return Response(serializer)

    def post(self, request):

        role_data = UserRoleDataInterface(
            code=request.data.get("code"),
            label=request.data.get("label"),
        )

        role = CreateUserRoleUseCase(ConfigurationRepository.role_repository()).create_user_role(role_data)

        serializer = UserRoleResponseSerializer(role).data

        ActivityCoordinator().track_activity(request, role)

        return Response(serializer, status=status.HTTP_201_CREATED)

    def put(self, request, role_id):

        role_data = UserRoleDataInterface(
            id=role_id,
            code=request.data.get("code"),
            label=request.data.get("label"),
        )

        role = PutUserRoleUseCase(ConfigurationRepository.role_repository()).put_user_role(role_data)

        serializer = UserRoleResponseSerializer(role).data

        ActivityCoordinator().track_activity(request, role)

        return Response(serializer)

    def delete(self, request, role_id):

        use_case = DeleteUserRoleUseCase(
            ConfigurationRepository.role_repository(),
            ConfigurationRepository.user_repository(),
        )

        role = use_case.delete_user_role(role_id)

        serializer = UserRoleResponseSerializer(role).data

        ActivityCoordinator().track_activity(request, role)

        return Response(serializer, status=status.HTTP_200_OK)
