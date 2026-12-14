from user_authentication.domain.application.interfaces.user_authentication_data import UserAuthenticationDataInterface
from user_authentication.domain.application.interfaces.message_data import MessageDataInterface
from user_authentication.domain.application.usecases.boundaries.user_authentication_boundaries import UserAuthenticationBoundaries
from user_authentication.domain.application.usecases.boundaries.message_boundaries import MessageBoundaries

from users.domain.application.usecases.get_user import GetUserUseCase
from users.infrastructure.error_list.user_error_list import UserErrorList

from common.exceptions.validation_error import ValidationError


class ForgotPasswordUseCase:

    def __init__(self, user_repository, authentication_repository):
        self.user_repository = user_repository
        self.authentication_repository = authentication_repository

    def forgot_password(self, authentication_data: UserAuthenticationDataInterface) -> MessageDataInterface:

        authentication = UserAuthenticationBoundaries.input_boundary(authentication_data)

        if not authentication.identifier:
            ValidationError.raise_error(UserErrorList.INVALID_CREDENTIALS)

        user = GetUserUseCase(self.user_repository).get_user_by_email(authentication.identifier)

        token = self.authentication_repository.generate_password_setup_token(user.id, "PASSWORD_RESET")

        self.authentication_repository.send_password_reset_email(user.email, token)

        message =  MessageBoundaries.output_boundary(UserErrorList.PASSWORD_RESET_LINK_SENT)
        
        return message