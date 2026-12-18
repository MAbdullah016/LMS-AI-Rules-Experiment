from typing import Optional

from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.boundaries.user_boundaries import UserBoundaries
from users.infrastructure.error_list.user_error_list import UserErrorList

from common.exceptions.validation_error import ValidationError


class DeleteUserUseCase:

    def __init__(self, user_repository):
        self.user_repository = user_repository

    def deactivate_user_by_id(self, user_id: Optional[int] = None) -> UserDataInterface:

        if user_id is None or not isinstance(user_id, int):
            ValidationError.raise_error(UserErrorList.INVALID_USER_ID)

        existing = self.user_repository.get_by_id(user_id)

        if existing is None:
            ValidationError.raise_error(UserErrorList.USER_NOT_FOUND)

        if not existing.is_active:
            ValidationError.raise_error(UserErrorList.USER_ALREADY_INACTIVE)

        deactivated = self.user_repository.deactivate(existing.id)
        result = UserBoundaries.output_boundary(deactivated)

        return result

    def deactivate_user_by_email(self, email: Optional[str] = None) -> UserDataInterface:

        if email is not None:
            existing = self.user_repository.get_by_email(email)
        else:
            ValidationError.raise_error(UserErrorList.EMAIL_NOT_FOUND)

        if existing is None:
            ValidationError.raise_error(UserErrorList.USER_NOT_FOUND)

        if not existing.is_active:
            ValidationError.raise_error(UserErrorList.USER_ALREADY_INACTIVE)

        deactivated = self.user_repository.deactivate(existing.id)
        result = UserBoundaries.output_boundary(deactivated)

        return result

    def delete_user_by_id(self, user_id: Optional[int] = None) -> UserDataInterface:

        if user_id is None or not isinstance(user_id, int):
            ValidationError.raise_error(UserErrorList.INVALID_USER_ID)

        existing = self.user_repository.get_by_id(user_id)

        if existing is None:
            ValidationError.raise_error(UserErrorList.USER_NOT_FOUND)

        deleted = self.user_repository.delete(existing.id)
        result = UserBoundaries.output_boundary(deleted)

        return result

    def delete_user_by_email(self, email: Optional[str] = None) -> UserDataInterface:

        if email is not None:
            existing = self.user_repository.get_by_email(email)
        else:
            ValidationError.raise_error(UserErrorList.EMAIL_NOT_FOUND)

        if existing is None:
            ValidationError.raise_error(UserErrorList.USER_NOT_FOUND)

        deleted = self.user_repository.delete(existing.id)
        result = UserBoundaries.output_boundary(deleted)

        return result