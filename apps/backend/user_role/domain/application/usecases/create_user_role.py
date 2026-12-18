
from user_role.domain.application.interfaces.user_role_data import UserRoleDataInterface
from user_role.domain.application.usecases.boundaries.user_role_boundaries import UserRoleBoundaries
from common.exceptions.validation_error import ValidationError
from users.infrastructure.error_list.user_error_list import UserErrorList


class CreateUserRoleUseCase:

    def __init__(self, user_role_repository):
        self.user_role_repository = user_role_repository

    def create_user_role(self, role_data: UserRoleDataInterface) -> UserRoleDataInterface:

        entity = UserRoleBoundaries.input_boundary(role_data)

        existing = self.user_role_repository.get_by_code(entity.code)

        if existing is not None:
            ValidationError.raise_error(UserErrorList.ROLE_ALREADY_EXISTS)

        saved = self.user_role_repository.create(entity)

        return UserRoleBoundaries.output_boundary(saved)
