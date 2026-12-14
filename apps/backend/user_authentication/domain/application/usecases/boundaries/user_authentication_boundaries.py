
from user_authentication.domain.application.interfaces.user_authentication_data import UserAuthenticationDataInterface
from user_authentication.domain.entities.user_authentication import UserAuthenticationEntity


class UserAuthenticationBoundaries:

    @classmethod
    def input_boundary(cls, authentication_data: UserAuthenticationDataInterface) -> UserAuthenticationEntity:

        return UserAuthenticationEntity(
            identifier=authentication_data.identifier,
            password=authentication_data.password,
            confirm_password=authentication_data.confirm_password,
            token=authentication_data.token,
            user_id=authentication_data.user_id,
            is_valid=authentication_data.is_valid
        )

    @classmethod
    def output_boundary(cls, authentication: UserAuthenticationEntity) -> UserAuthenticationDataInterface:

        return UserAuthenticationDataInterface(
            identifier=authentication.identifier,
            user_id=authentication.user_id,
            is_valid=authentication.is_valid
        )
