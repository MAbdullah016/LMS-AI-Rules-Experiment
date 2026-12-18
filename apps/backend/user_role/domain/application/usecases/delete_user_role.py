from user_role.domain.application.interfaces.user_role_data import UserRoleDataInterface
from user_role.domain.application.usecases.boundaries.user_role_boundaries import UserRoleBoundaries
from common.exceptions.validation_error import ValidationError
from users.infrastructure.error_list.user_error_list import UserErrorList


class DeleteUserRoleUseCase:

    def __init__(self, user_role_repository, user_repository):
        self.user_role_repository = user_role_repository
        self.user_repository = user_repository

    def delete_user_role(self, role_id: int) -> UserRoleDataInterface:

        existing = self.user_role_repository.get_by_id(role_id)

        if existing is None:
            ValidationError.raise_error(UserErrorList.ROLE_NOT_FOUND)

        if self.user_repository.exists_by_role_id(existing.id):
            ValidationError.raise_error(UserErrorList.ROLE_HAS_USERS)

        deleted = self.user_role_repository.delete(existing.id)

        return UserRoleBoundaries.output_boundary(deleted)