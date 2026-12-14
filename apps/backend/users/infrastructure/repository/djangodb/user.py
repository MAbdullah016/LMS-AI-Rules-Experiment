from typing import List, Optional
 
from common.pagination.pagination import PaginatedEntityPage, PaginatedRepository
from users.domain.entities.user import UserEntity
from users.models.user import User as UserModel
from users.operations.user import UserOperations
 
 
def _to_entity(model: UserModel) -> UserEntity:
    return UserEntity(
        id=model.id,
        name=model.name,
        email=model.email,
        phone_number=model.phone_number,
        role_id=model.role_id,
        is_active=model.is_active,
        last_login=model.last_login,
    )
 
 
class DjangoUserRepository:
 
    def create(self, user: UserEntity) -> UserEntity:
        model = UserOperations.create_user(user)
        return _to_entity(model)
 
    def get_by_id(self, user_id: int) -> Optional[UserEntity]:
        try:
            return _to_entity(UserOperations.get_user_by_id(user_id))
        except UserModel.DoesNotExist:
            return None
 
    def get_by_email(self, email: str) -> Optional[UserEntity]:
        try:
            return _to_entity(UserOperations.get_user_by_email(email))
        except UserModel.DoesNotExist:
            return None
 
    def list_all(self, role_id: Optional[int] = None) -> List[UserEntity]:
        return [
            _to_entity(model)
            for model in UserOperations.list_users(role_id=role_id)
        ]
 
    def get_paginated_users(
        self,
        limit: int,
        offset: int,
    ) -> PaginatedEntityPage[UserEntity]:
        return PaginatedRepository.execute(
            fetch_page=UserOperations.list_users_paginated,
            to_entity=_to_entity,
            limit=limit,
            offset=offset,
        )
 
    def update(self, user: UserEntity) -> UserEntity:
        model = UserOperations.update_user(user)
        return _to_entity(model)
 
    def delete(self, user_id: int) -> UserEntity:
        return _to_entity(UserOperations.delete_user(user_id))
 
    def deactivate(self, user_id: int) -> UserEntity:
        return _to_entity(UserOperations.deactivate_user(user_id))
 
    def exists_by_role_id(self, role_id: int) -> bool:
        return UserOperations.exists_by_role_id(role_id)