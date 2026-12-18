from user_authentication.domain.application.interfaces.user_authentication_data import (
    UserAuthenticationDataInterface,
)
from user_authentication.domain.application.usecases.boundaries.user_authentication_boundaries import (
    UserAuthenticationBoundaries,
)
from users.infrastructure.error_list.user_error_list import UserErrorList
from common.exceptions.validation_error import ValidationError


class ForgotPasswordUseCase:

    def __init__(
        self,
        user_repository,
        user_authentication_repository,
    ):
        self.user_repository = user_repository
        self.user_authentication_repository = user_authentication_repository

    def forgot_password(self, authentication_data: UserAuthenticationDataInterface) -> UserAuthenticationDataInterface:

        entity = UserAuthenticationBoundaries.input_boundary(authentication_data)

        user = self.user_repository.get_by_email(entity.identifier)

        if user is None:
            ValidationError.raise_error(UserErrorList.EMAIL_NOT_FOUND)

        token = self.user_authentication_repository.generate_password_setup_token(user_id=user.id, token_purpose="PASSWORD_RESET")

        self.user_authentication_repository.send_password_reset_email(user=user, token=token)

        result = UserAuthenticationBoundaries.output_boundary(entity)

        ValidationError.raise_error(UserErrorList.PASSWORD_RESET_LINK_SENT)

        return result