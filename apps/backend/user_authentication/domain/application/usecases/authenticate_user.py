from user_authentication.domain.application.interfaces.user_authentication_data import (
    UserAuthenticationDataInterface,
)
from user_authentication.domain.application.usecases.boundaries.user_authentication_boundaries import (
    UserAuthenticationBoundaries,
)

from users.domain.application.usecases.boundaries.user_boundaries import (
    UserBoundaries,
)
from users.infrastructure.error_list.user_error_list import UserErrorList
from common.exceptions.validation_error import ValidationError


class AuthenticateUserUseCase:

    def __init__(
        self,
        user_repository,
        authentication_repository,
    ):
        self.user_repository = user_repository
        self.authentication_repository = authentication_repository

    def authenticate_user(self, authentication_data: UserAuthenticationDataInterface):

        authentication = UserAuthenticationBoundaries.input_boundary(authentication_data)

        user = self.authentication_repository.verify_password(
            authentication.identifier,
            authentication.password,
        )

        if user is None:
            ValidationError.raise_error(UserErrorList.INVALID_CREDENTIALS)

        if not user.is_active:
            ValidationError.raise_error(UserErrorList.INACTIVE_ACCOUNT)

        self.authentication_repository.touch_last_login(user.id)

        return UserBoundaries.output_boundary(user)