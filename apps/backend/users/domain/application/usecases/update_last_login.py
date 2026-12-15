from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.boundaries.user_boundaries import UserBoundaries
from users.infrastructure.error_list.user_error_list import UserErrorList
from common.exceptions.validation_error import ValidationError


class UpdateLastLoginUseCase:

    def __init__(self, user_repository):
        self.user_repository = user_repository

    def update_last_login(self, user_id: int) -> UserDataInterface:

        updated_user = self.user_repository.touch_last_login(user_id)

        if updated_user is None:
            ValidationError.raise_error(UserErrorList.USER_NOT_FOUND)

        return UserBoundaries.output_boundary(updated_user)