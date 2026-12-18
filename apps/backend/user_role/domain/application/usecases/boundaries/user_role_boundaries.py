from user_role.domain.application.interfaces.user_role_data import UserRoleDataInterface
from user_role.domain.entities.user_role import UserRoleEntity
 
 
class UserRoleBoundaries:
 
    @classmethod
    def input_boundary(cls, data: UserRoleDataInterface):
        return UserRoleEntity(
            id=data.id,
            code=data.code,
            label=data.label,
        )
 
    @classmethod
    def output_boundary(cls, role: UserRoleEntity):
        return UserRoleDataInterface(
            id=role.id,
            code=role.code,
            label=role.label,
        )