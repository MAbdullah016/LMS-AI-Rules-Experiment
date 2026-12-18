from typing import List, Optional

from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.boundaries.user_boundaries import UserBoundaries
from users.infrastructure.error_list.user_error_list import UserErrorList
from common.exceptions.validation_error import ValidationError
from common.pagination.pagination import PaginatedQuery, PaginatedResult


class GetUserUseCase:

    def __init__(self, user_repository):
        self.user_repository = user_repository

    def get_user(self, user_id: Optional[int]) -> UserDataInterface:
        if not isinstance(user_id, int) or isinstance(user_id, bool):
            ValidationError.raise_error(UserErrorList.USER_ID_INVALID_TYPE)

        if user_id <= 0:
            ValidationError.raise_error(UserErrorList.USER_NOT_FOUND)

        user = self.user_repository.get_by_id(user_id)

        if user is None:
            ValidationError.raise_error(UserErrorList.USER_NOT_FOUND)

        return UserBoundaries.output_boundary(user)


    def get_users_page(
        self, limit: int, offset: int,
    ) -> PaginatedResult[UserDataInterface]:

        return PaginatedQuery.paginated_query(
            fetch_page=self.user_repository.get_paginated_users,
            limit=limit,
            offset=offset,
            output_boundary=UserBoundaries.output_list_boundary,
        )

    def get_all_users(self) -> list[UserDataInterface]:
        users = self.user_repository.list_all()

        if not users:
            ValidationError.raise_error(UserErrorList.USERS_NOT_FOUND)

        return UserBoundaries.output_list_boundary(users)