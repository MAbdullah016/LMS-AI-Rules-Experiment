from user_authentication.domain.application.interfaces.user_authentication_data import (
    UserAuthenticationDataInterface,
)
from user_authentication.domain.application.usecases.boundaries.user_authentication_boundaries import (
    UserAuthenticationBoundaries,
)
from users.infrastructure.error_list.user_error_list import UserErrorList
from common.exceptions.validation_error import ValidationError


class CreatePasswordUseCase:

    def __init__(self, user_repository, authentication_repository):
        self.user_repository = user_repository
        self.authentication_repository = authentication_repository

    def create_password(self, token: str, authentication_data: UserAuthenticationDataInterface):

        authentication = UserAuthenticationBoundaries.input_boundary(authentication_data)

        user_id = self.authentication_repository.get_valid_user_id(token)

        if user_id is None:
            ValidationError.raise_error(UserErrorList.INVALID_CREDENTIALS)

        user = self.user_repository.get_by_id(user_id)

        if user is None:
            ValidationError.raise_error(UserErrorList.USER_NOT_FOUND)

        if self.authentication_repository.has_password(user_id):
            ValidationError.raise_error(UserErrorList.PASSWORD_ALREADY_SET)

        self.authentication_repository.set_password(user_id, authentication.password)

        self.authentication_repository.mark_token_as_used(token)

        return user