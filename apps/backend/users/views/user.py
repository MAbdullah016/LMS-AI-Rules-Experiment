from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
 
from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.create_user import CreateUserUseCase
from users.domain.application.usecases.delete_user import DeleteUserUseCase
from users.domain.application.usecases.get_user import GetUserUseCase
from users.domain.application.usecases.put_user import PutUserUseCase
from users.serializers.user import UserResponseSerializer
from repo_configuration.config import ConfigurationRepository
from activity.activity_manager.activity_coordinator import ActivityCoordinator
from common.manager_permission.permissions import IsAuthenticated, IsSuperUser
from common.pagination.pagination_response import paginated_list_response
 
 
class UserView(APIView):
 
    permission_classes = [IsSuperUser, IsAuthenticated]
 
    def get(self, request, user_id=None):
        use_case = GetUserUseCase(ConfigurationRepository.user_repository())
 
        if user_id is not None:
            user = use_case.get_user(user_id)
            serializer = UserResponseSerializer(user).data
            return Response(serializer)
 
        return paginated_list_response(
            request,
            use_case.get_users_page,
            UserResponseSerializer,
        )
 
    def post(self, request):
        user_data = UserDataInterface(
            name=request.data.get("name"),
            email=request.data.get("email"),
            phone_number=request.data.get("phone_number"),
            role_id=request.data.get("role_id"),
        )
 
        user_result = CreateUserUseCase(
            ConfigurationRepository.user_repository(),
            ConfigurationRepository.role_repository(),
        ).create_user(user_data)
 
        serializer = UserResponseSerializer(user_result).data
        ActivityCoordinator().track_activity(request, user_result)
 
        return Response(serializer, status=status.HTTP_201_CREATED)
 
    def put(self, request, user_id):
        user_data = UserDataInterface(
            id=user_id,
            name=request.data.get("name"),
            email=request.data.get("email"),
            phone_number=request.data.get("phone_number"),
            role_id=request.data.get("role_id"),
        )
 
        user_result, old_data = PutUserUseCase(
            ConfigurationRepository.user_repository(),
            ConfigurationRepository.role_repository(),
        ).put_user(user_data)
 
        serializer = UserResponseSerializer(user_result).data
        ActivityCoordinator().track_activity(
            request,
            user_result,
            old_data=old_data,
            new_data=user_result,
        )
 
        return Response(serializer)
 
    def delete(self, request, user_id=None):
        use_case = DeleteUserUseCase(ConfigurationRepository.user_repository())
 
        if user_id is not None:
            user_result = use_case.delete_user_by_id(user_id)
           
        elif request.data.get("email") is not None:
            user_result = use_case.delete_user_by_email(request.data.get("email"))
 
        serializer = UserResponseSerializer(user_result).data
       
        ActivityCoordinator().track_activity(request, user_result)
 
        return Response(serializer, status=status.HTTP_200_OK)