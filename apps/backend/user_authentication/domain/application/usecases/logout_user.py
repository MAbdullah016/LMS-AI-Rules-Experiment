from user_authentication.domain.application.usecases.boundaries.message_boundaries import MessageBoundaries
from users.infrastructure.error_list.user_error_list import UserErrorList
from common.exceptions.validation_error import ValidationError
from users.domain.application.usecases.get_user import GetUserUseCase


class LogoutUserUseCase:

    def __init__(self, user_repository, authentication_repository):
        self.user_repository = user_repository
        self.authentication_repository = authentication_repository

    def logout(self, refresh_token: str) -> tuple:

        if not refresh_token:
            ValidationError.raise_error(UserErrorList.REFRESH_TOKEN_REQUIRED)

        user_id = self.authentication_repository.blacklist_refresh_token(refresh_token)

        if user_id is None:
            ValidationError.raise_error(UserErrorList.INVALID_REFRESH_TOKEN)

        user = GetUserUseCase(self.user_repository).get_user(user_id)

        message = MessageBoundaries.output_boundary(UserErrorList.LOGOUT_SUCCESS)

        return message, user