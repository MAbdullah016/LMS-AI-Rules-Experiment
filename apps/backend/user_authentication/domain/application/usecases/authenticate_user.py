from user_authentication.domain.application.interfaces.user_authentication_data import UserAuthenticationDataInterface
from user_authentication.domain.application.usecases.boundaries.user_authentication_boundaries import UserAuthenticationBoundaries
from user_authentication.domain.application.usecases.verify_password import VerifyPasswordUseCase
from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.boundaries.user_boundaries import UserBoundaries
from users.domain.application.usecases.get_user import GetUserUseCase
from users.domain.application.usecases.update_last_login import UpdateLastLoginUseCase
from users.infrastructure.error_list.user_error_list import UserErrorList
from common.exceptions.validation_error import ValidationError


class AuthenticateUserUseCase:

    def __init__(self, user_repository, authentication_repository):
        self.user_repository = user_repository
        self.authentication_repository = authentication_repository

    def authenticate_user(self, authentication_data: UserAuthenticationDataInterface) -> UserDataInterface:

        authentication = UserAuthenticationBoundaries.input_boundary(authentication_data)

        # 1. Validate login input
        if not authentication.identifier or not authentication.password:
            ValidationError.raise_error(UserErrorList.INVALID_CREDENTIALS)

        # 2. Retrieve user
        user = GetUserUseCase(self.user_repository).get_user_by_email(authentication.identifier)

        if user is None:
             ValidationError.raise_error(UserErrorList.INVALID_CREDENTIALS)

        # 3. Check account status
        if not user.is_active:
            ValidationError.raise_error(UserErrorList.INACTIVE_ACCOUNT)

        # 4. Verify password
        verification = VerifyPasswordUseCase(self.authentication_repository).verify_password(user.id, authentication.password)

        if not verification.is_valid:
            ValidationError.raise_error(UserErrorList.INVALID_CREDENTIALS)

        # 5. Update last login
        UpdateLastLoginUseCase(self.user_repository).update_last_login(user.id)

        # 6. Return authenticated user
        return UserBoundaries.output_boundary(user)