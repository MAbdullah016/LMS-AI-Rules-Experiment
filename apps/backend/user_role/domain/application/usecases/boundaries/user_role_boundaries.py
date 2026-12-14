from user_role.domain.application.interfaces.user_role_data import UserRoleDataInterface
from user_role.domain.entities.user_role import UserRoleEntity


class UserRoleBoundaries:

    @staticmethod
    def input_boundary(data: UserRoleDataInterface) -> UserRoleEntity:
        return UserRoleEntity(
            id=data.id,
            code=data.code,
            label=data.label,
        )

    @staticmethod
    def output_boundary(role: UserRoleEntity) -> UserRoleDataInterface:
        return UserRoleDataInterface(
            id=role.id,
            code=role.code,
            label=role.label,
        )