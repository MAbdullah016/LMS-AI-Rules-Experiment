from copy import deepcopy

from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.boundaries.user_boundaries import UserBoundaries
from users.infrastructure.error_list.user_error_list import UserErrorList
from common.exceptions.validation_error import ValidationError
from user_role.domain.application.usecases.get_user_role import GetUserRoleUseCase


class PutUserUseCase:

    def __init__(self, user_repository, user_role_repository):
        self.user_repository = user_repository
        self.user_role_repository = user_role_repository

    def put_user(self, user_data: UserDataInterface):
        entity = UserBoundaries.input_boundary(user_data)

        existing = self.user_repository.get_by_id(entity.id)

        if existing is None:
            ValidationError.raise_error(UserErrorList.USER_NOT_FOUND)

        existing_snapshot = deepcopy(existing)

        email_user = self.user_repository.get_by_email(entity.email)

        if email_user is not None and email_user.id != existing.id:
            ValidationError.raise_error(UserErrorList.EMAIL_ALREADY_EXISTS)

        GetUserRoleUseCase(self.user_role_repository).get_user_role_by_id(
            entity.role_id,
        )

        updated = self.user_repository.update(entity)
        result = UserBoundaries.output_boundary(updated)

        return result, UserBoundaries.output_boundary(existing_snapshot)