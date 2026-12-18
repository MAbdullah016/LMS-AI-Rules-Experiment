from typing import List, Optional
 
from user_role.domain.entities.user_role import UserRoleEntity
from user_role.models.user_role import UserRole as UserRoleModel
 
 
def _to_entity(model: UserRoleModel) -> UserRoleEntity:
    return UserRoleEntity(
        id=model.id,
        code=model.code,
        label=model.label,
    )
 
 
class DjangoUserRoleRepository:
 
    def get_by_code(self, code: str) -> Optional[UserRoleEntity]:
        try:
            return _to_entity(UserRoleModel.objects.get(code=code.strip().upper()))
        except UserRoleModel.DoesNotExist:
            return None
 
    def list_all(self) -> List[UserRoleEntity]:
        return [_to_entity(model) for model in UserRoleModel.objects.all()]
 
    def get_by_id(self, role_id: int) -> Optional[UserRoleEntity]:
        try:
            return _to_entity(UserRoleModel.objects.get(pk=role_id))
        except UserRoleModel.DoesNotExist:
            return None
 
    def create(self, role_entity: UserRoleEntity) -> UserRoleEntity:
        model = UserRoleModel.objects.create(
            code=role_entity.code,
            label=role_entity.label,
        )
 
        return _to_entity(model)
 
    def update(self, role_entity: UserRoleEntity) -> Optional[UserRoleEntity]:
        try:
            model = UserRoleModel.objects.get(pk=role_entity.id)
        except UserRoleModel.DoesNotExist:
            return None
 
        model.code = role_entity.code
        model.label = role_entity.label
        model.save()
 
        return _to_entity(model)
 
    def delete(self, role_id: int) -> Optional[UserRoleEntity]:
        try:
            role = UserRoleModel.objects.get(pk=role_id)
        except UserRoleModel.DoesNotExist:
            return None
 
        entity = _to_entity(role)
        role.delete()
 
        return entity