from typing import Optional

from users.domain.entities.user import UserEntity
from users.models.user import User as UserModel

from user_authentication.operations.user_authentication import (
    UserAuthenticationOperations,
)


def _to_entity(model: UserModel) -> UserEntity:
    return UserEntity(
        id=model.id,
        name=model.name,
        email=model.email,
        phone=model.phone,
        role_id=model.role_id,
        is_active=model.is_active,
        last_login=model.last_login,
    )


class DjangoUserAuthenticationRepository:

    def verify_password(
        self,
        identifier: str,
        password: str,
        user_id: Optional[int] = None,
    ) -> Optional[UserEntity]:

        model = UserAuthenticationOperations.check_password(
            identifier,
            password,
            user_id=user_id,
        )

        if model is None:
            return None

        return _to_entity(model)

    def touch_last_login(self, user_id: int) -> None:
        UserAuthenticationOperations.touch_last_login(user_id)

    def generate_password_setup_token(self, user_id: int) -> str:
        return UserAuthenticationOperations.generate_password_setup_token(user_id)

    def get_valid_user_id(self, token: str) -> Optional[int]:
        return UserAuthenticationOperations.get_valid_user_id(token)

    def has_password(self, user_id: int) -> bool:
        return UserAuthenticationOperations.has_password(user_id)

    def set_password(self, user_id: int, password: str) -> UserEntity:
        model = UserAuthenticationOperations.set_password(user_id, password)
        return _to_entity(model)

    def mark_token_as_used(self, token: str) -> None:
        UserAuthenticationOperations.mark_token_as_used(token)