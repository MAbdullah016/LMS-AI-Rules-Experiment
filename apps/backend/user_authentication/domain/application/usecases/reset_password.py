from user_authentication.domain.application.interfaces.user_authentication_data import UserAuthenticationDataInterface
from user_authentication.domain.application.interfaces.message_data import MessageDataInterface
from users.domain.application.usecases.boundaries.user_boundaries import UserBoundaries
from user_authentication.domain.application.usecases.boundaries.user_authentication_boundaries import UserAuthenticationBoundaries
from user_authentication.domain.application.usecases.boundaries.message_boundaries import MessageBoundaries

from users.domain.application.interfaces.user_data import UserDataInterface
from users.infrastructure.error_list.user_error_list import UserErrorList

from common.exceptions.validation_error import ValidationError


class ResetPasswordUseCase:

    def __init__(self, authentication_repository):
        self.authentication_repository = authentication_repository

    def reset_password(self, authentication_data: UserAuthenticationDataInterface) -> tuple[MessageDataInterface, UserDataInterface]:

        authentication = UserAuthenticationBoundaries.input_boundary(authentication_data)

        # Validate required fields
        if not authentication.token:
            ValidationError.raise_error(UserErrorList.INVALID_CREDENTIALS)

        if not authentication.password or not authentication.confirm_password:
            ValidationError.raise_error(UserErrorList.PASSWORD_REQUIRED)

        # Validate password confirmation
        if authentication.password != authentication.confirm_password:
            ValidationError.raise_error(UserErrorList.PASSWORD_MISMATCH)

        # Reset password
        updated_user = self.authentication_repository.reset_password(
            authentication.token,
            "PASSWORD_RESET",
            authentication.password,
        )

        if updated_user is None:
            ValidationError.raise_error(UserErrorList.INVALID_CREDENTIALS)

        # Prepare output
        message_data = MessageBoundaries.output_boundary(UserErrorList.PASSWORD_RESET_SUCCESS)

        user_data = UserBoundaries.output_boundary(updated_user)

        return message_data, user_data