from user_role.domain.application.interfaces.user_role_data import UserRoleDataInterface

from user_role.domain.application.usecases.boundaries.user_role_boundaries import UserRoleBoundaries

from common.exceptions.validation_error import ValidationError

from users.infrastructure.error_list.user_error_list import UserErrorList


class GetUserRoleUseCase:

    def __init__(self, user_role_repository):
        self.user_role_repository = user_role_repository

    def get_user_role(self, code) -> UserRoleDataInterface:

        if not isinstance(code, str):
            ValidationError.raise_error(UserErrorList.ROLE_NOT_FOUND)

        role_code = code.strip().upper()

        role = self.user_role_repository.get_by_code(role_code)

        if role is None:
            ValidationError.raise_error(UserErrorList.ROLE_NOT_FOUND)

        return UserRoleBoundaries.output_boundary(role)

    def get_user_role_by_id(self, role_id: int) -> UserRoleDataInterface:

        if not isinstance(role_id, int) or isinstance(role_id, bool):
            ValidationError.raise_error(UserErrorList.ROLE_NOT_FOUND)

        if role_id <= 0:
            ValidationError.raise_error(UserErrorList.ROLE_NOT_FOUND)

        role = self.user_role_repository.get_by_id(role_id)

        if role is None:
            ValidationError.raise_error(UserErrorList.ROLE_NOT_FOUND)

        return UserRoleBoundaries.output_boundary(role)

    def get_all_user_roles(self):
        roles = self.user_role_repository.list_all()

        if not roles:
            ValidationError.raise_error(UserErrorList.ROLES_NOT_FOUND)

        return [UserRoleBoundaries.output_boundary(role) for role in roles]