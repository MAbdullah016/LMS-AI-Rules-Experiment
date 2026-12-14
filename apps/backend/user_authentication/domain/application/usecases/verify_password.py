from user_authentication.domain.application.interfaces.user_authentication_data import UserAuthenticationDataInterface
from user_authentication.domain.application.usecases.boundaries.user_authentication_boundaries import UserAuthenticationBoundaries
from users.infrastructure.error_list.user_error_list import UserErrorList
from user_authentication.domain.entities.user_authentication import UserAuthenticationEntity
from common.exceptions.validation_error import ValidationError


class VerifyPasswordUseCase:

    def __init__(self, authentication_repository):
        self.authentication_repository = authentication_repository

    def verify_password(self, user_id: int, password: str) -> UserAuthenticationDataInterface:

        authentication = UserAuthenticationEntity(user_id=user_id, password=password)

        if not authentication.password:
            ValidationError.raise_error(UserErrorList.INVALID_CREDENTIALS)

            is_valid = self.authentication_repository.verify_password("", user_id, password)

            authentication = UserAuthenticationEntity(user_id=user_id, is_valid=is_valid)

            result =  UserAuthenticationBoundaries.output_boundary(authentication)

            return result