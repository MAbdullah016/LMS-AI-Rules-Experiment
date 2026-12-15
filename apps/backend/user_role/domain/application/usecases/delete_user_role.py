from user_role.domain.application.interfaces.user_role_data import UserRoleDataInterface
from user_role.domain.application.usecases.boundaries.user_role_boundaries import UserRoleBoundaries
from user_role.domain.application.usecases.get_user_role import GetUserRoleUseCase
from users.domain.application.usecases.get_user import GetUserUseCase
from common.exceptions.validation_error import ValidationError
from users.infrastructure.error_list.user_error_list import UserErrorList


class DeleteUserRoleUseCase:

    def __init__(self, user_role_repository, user_repository):
        self.user_role_repository = user_role_repository
        self.user_repository = user_repository

    def delete_user_role(self, role_id: int) -> UserRoleDataInterface:

        existing = GetUserRoleUseCase(self.user_role_repository).get_user_role_by_id(role_id)

        if existing is None:
            ValidationError.raise_error(UserErrorList.ROLE_NOT_FOUND)

        users = GetUserUseCase(self.user_repository).get_user_by_role_id(existing.id)

        if users:
            ValidationError.raise_error(UserErrorList.ROLE_HAS_USERS)

        deleted = self.user_role_repository.delete(existing.id)

        result = UserRoleBoundaries.output_boundary(deleted)
        return result