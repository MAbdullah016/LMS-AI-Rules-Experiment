from typing import List, Optional

from user_role.domain.application.interfaces.user_role_data import UserRoleDataInterface
from user_role.domain.application.usecases.boundaries.user_role_boundaries import UserRoleBoundaries


class GetUserRoleUseCase:

    def __init__(self, user_role_repository):
        self.user_role_repository = user_role_repository

    def get_user_role(self, code: str) -> Optional[UserRoleDataInterface]:

        role_code = UserRoleBoundaries.input_code_boundary(code)
        role = self.user_role_repository.get_by_code(role_code)

        if role is None:
            return None

        return UserRoleBoundaries.output_boundary(role)

    def get_user_role_by_id(self, role_id: int) -> Optional[UserRoleDataInterface]:

        validated_role_id = UserRoleBoundaries.input_id_boundary(role_id)
        role = self.user_role_repository.get_by_id(validated_role_id)

        if role is None:
            return None

        return UserRoleBoundaries.output_boundary(role)

    def get_all_user_roles(self) -> List[UserRoleDataInterface]:

        roles = self.user_role_repository.list_all()

        return [UserRoleBoundaries.output_boundary(role) for role in roles]