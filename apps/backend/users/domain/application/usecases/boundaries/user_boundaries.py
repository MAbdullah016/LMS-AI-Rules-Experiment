from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.entities.user import UserEntity


class UserBoundaries:

    @classmethod
    def input_boundary(cls, user_data: UserDataInterface) -> UserEntity:
        return UserEntity(
            id=user_data.id,
            name=(user_data.name or "").strip(),
            email=(user_data.email or "").strip().lower(),
            phone_number=(user_data.phone_number or "").strip(),
            role_id=user_data.role_id,
            is_active=user_data.is_active if user_data.is_active is not None else True,
            last_login=user_data.last_login,
        )

    @classmethod
    def output_boundary(cls, user: UserEntity) -> UserDataInterface:
        return UserDataInterface(
            id=user.id,
            name=user.name,
            email=user.email,
            phone_number=user.phone_number,
            role_id=user.role_id,
            is_active=user.is_active,
            last_login=user.last_login,
        )

    @classmethod
    def input_list_boundary(cls, user_data_list: list[UserDataInterface]) -> list[UserEntity]:
        return [cls.input_boundary(user_data) for user_data in user_data_list]

    @classmethod
    def output_list_boundary(cls, users: list[UserEntity]) -> list[UserDataInterface]:
        return [cls.output_boundary(user) for user in users]