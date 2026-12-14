from user_authentication.domain.application.interfaces.user_authentication_data import UserAuthenticationDataInterface
from user_authentication.domain.application.interfaces.message_data import MessageDataInterface
from user_authentication.domain.application.usecases.boundaries.user_authentication_boundaries import UserAuthenticationBoundaries
from user_authentication.domain.application.usecases.boundaries.message_boundaries import MessageBoundaries

from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.get_user import GetUserUseCase
from users.infrastructure.error_list.user_error_list import UserErrorList

from common.exceptions.validation_error import ValidationError


class CreatePasswordUseCase:

    def __init__(self, user_repository, authentication_repository):
        self.user_repository = user_repository
        self.authentication_repository = authentication_repository

    def create_password(self, authentication_data: UserAuthenticationDataInterface) -> tuple[MessageDataInterface, UserDataInterface]:

        authentication = UserAuthenticationBoundaries.input_boundary(authentication_data)

        if not authentication.token:
            ValidationError.raise_error(UserErrorList.INVALID_CREDENTIALS)

        if not authentication.password or not authentication.confirm_password:
            ValidationError.raise_error(UserErrorList.PASSWORD_REQUIRED)

        if authentication.password != authentication.confirm_password:
            ValidationError.raise_error(UserErrorList.PASSWORD_MISMATCH)

        user_id = self.authentication_repository.get_valid_user_id(authentication.token, "PASSWORD_SETUP")

        if user_id is None:
            ValidationError.raise_error(UserErrorList.INVALID_CREDENTIALS)

        user = GetUserUseCase(self.user_repository).get_user(user_id)

        if self.authentication_repository.has_password(user_id):
            ValidationError.raise_error(UserErrorList.PASSWORD_ALREADY_SET)

        self.authentication_repository.set_password(user_id, authentication.password)

        self.authentication_repository.mark_token_as_used(authentication.token, "PASSWORD_SETUP")

        message_data = MessageBoundaries.output_boundary(UserErrorList.PASSWORD_CREATED_SUCCESS)

        return message_data, user