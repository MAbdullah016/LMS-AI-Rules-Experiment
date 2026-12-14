from typing import List, Optional
from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.boundaries.user_boundaries import UserBoundaries
from users.infrastructure.error_list.user_error_list import UserErrorList
from common.exceptions.validation_error import ValidationError
from common.pagination.pagination import PaginatedQuery, PaginatedResult
 
 
class GetUserUseCase:
 
    def __init__(self, user_repository):
        self.user_repository = user_repository
 
    def get_user(self, user_id: int) -> UserDataInterface:
        user = self.user_repository.get_by_id(user_id)
 
        if user is None:
            ValidationError.raise_error(UserErrorList.USER_NOT_FOUND)
 
        result = UserBoundaries.output_boundary(user)
        return result
 
    def get_user_by_email(self, email: str) -> Optional[UserDataInterface]:

        user = self.user_repository.get_by_email(email)

        if user is None:
            return None

        return UserBoundaries.output_boundary(user)

    def get_user_by_role_id(self, role_id: int) -> List[UserDataInterface]:
        users = self.user_repository.get_by_role_id(role_id)

        result = UserBoundaries.output_list_boundary(users)
        return result
 
    def get_all_users(self) -> List[UserDataInterface]:
        users = self.user_repository.list_all()
 
        result = UserBoundaries.output_list_boundary(users)
        return result
 
    def get_users_page(
        self,
        limit: int,
        offset: int,
    ) -> PaginatedResult[UserDataInterface]:
 
        result = PaginatedQuery.paginated_query(
            fetch_page=self.user_repository.get_paginated_users,
            limit=limit,
            offset=offset,
            output_boundary=UserBoundaries.output_list_boundary,
        )
        return result
 