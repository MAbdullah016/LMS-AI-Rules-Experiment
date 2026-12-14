from typing import List, Optional

from user_role.domain.entities.user_role import UserRoleEntity
from user_role.models.user_role import UserRole as UserRoleModel
from user_role.operations.user_role import UserRoleOperations


def _to_entity(model: UserRoleModel) -> UserRoleEntity:
    return UserRoleEntity(
        id=model.id,
        code=model.code,
        label=model.label,
    )


class DjangoUserRoleRepository:

    def create(self, role: UserRoleEntity) -> UserRoleEntity:
        model = UserRoleOperations.create_role(role)
        return _to_entity(model)

    def get_by_code(self, code: str) -> Optional[UserRoleEntity]:
        try:
            return _to_entity(
                UserRoleOperations.get_role_by_code(code.strip().upper())
            )
        except UserRoleModel.DoesNotExist:
            return None

    def get_by_id(self, role_id: int) -> Optional[UserRoleEntity]:
        try:
            return _to_entity(
                UserRoleOperations.get_role_by_id(role_id)
            )
        except UserRoleModel.DoesNotExist:
            return None

    def list_all(self) -> List[UserRoleEntity]:
        return [
            _to_entity(model)
            for model in UserRoleOperations.list_roles()
        ]

    def update(self, role: UserRoleEntity) -> Optional[UserRoleEntity]:
        try:
            model = UserRoleOperations.update_role(role)
            return _to_entity(model)
        except UserRoleModel.DoesNotExist:
            return None

    def delete(self, role_id: int) -> Optional[UserRoleEntity]:
        try:
            model = UserRoleOperations.delete_role(role_id)
            return _to_entity(model)
        except UserRoleModel.DoesNotExist:
            return None