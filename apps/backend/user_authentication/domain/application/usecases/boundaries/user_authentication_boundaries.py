from user_authentication.domain.application.interfaces.user_authentication_data import (
    UserAuthenticationDataInterface,
)
from user_authentication.domain.entities.user_authentication import (
    UserAuthenticationEntity,
)


class UserAuthenticationBoundaries:

    @classmethod
    def input_boundary(
        cls,
        authentication_data: UserAuthenticationDataInterface,
    ) -> UserAuthenticationEntity:

        UserAuthenticationEntity.validate_authentication(
            authentication_data.identifier,
            authentication_data.password,
            authentication_data.confirm_password,
        )

        return UserAuthenticationEntity(
            identifier=authentication_data.identifier,
            password=authentication_data.password,
            confirm_password=authentication_data.confirm_password,
        )

    @classmethod
    def output_boundary(
        cls,
        authentication: UserAuthenticationEntity,
    ) -> UserAuthenticationDataInterface:

        return UserAuthenticationDataInterface(
            identifier=authentication.identifier,
            password=authentication.password,
            confirm_password=authentication.confirm_password,
        )