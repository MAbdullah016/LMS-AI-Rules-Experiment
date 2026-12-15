from users.domain.application.usecases.get_user import GetUserUseCase
from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.boundaries.user_boundaries import UserBoundaries
from users.infrastructure.error_list.user_error_list import UserErrorList
from common.exceptions.validation_error import ValidationError
 
 
class DeleteUserUseCase:
 
    def __init__(self, user_repository):
        self.user_repository = user_repository
 
    def deactivate_user_by_id(self, user_id: int) -> UserDataInterface:
       
        existing = GetUserUseCase(self.user_repository).get_user(user_id)
       
        if not existing.is_active:
            ValidationError.raise_error(UserErrorList.USER_ALREADY_INACTIVE)
           
        deactivated = self.user_repository.deactivate(existing.id)
       
        return UserBoundaries.output_boundary(deactivated)
 
    def deactivate_user_by_email(self, email: str) -> UserDataInterface:
       
        existing = GetUserUseCase(self.user_repository).get_user_by_email(email)
       
        if not existing.is_active:
            ValidationError.raise_error(UserErrorList.USER_ALREADY_INACTIVE)
           
        deactivated = self.user_repository.deactivate(existing.id)
       
        return UserBoundaries.output_boundary(deactivated)
 
    def delete_user_by_id(self, user_id: int) -> UserDataInterface:
       
        existing = GetUserUseCase(self.user_repository).get_user(user_id)

        if existing is None:
            ValidationError.raise_error(UserErrorList.USER_NOT_FOUND)
       
        deleted = self.user_repository.delete(existing.id)
       
        return UserBoundaries.output_boundary(deleted)
 
    def delete_user_by_email(self, email: str) -> UserDataInterface:
       
        existing = GetUserUseCase(self.user_repository).get_user_by_email(email)

        if existing is None:
            ValidationError.raise_error(UserErrorList.USER_NOT_FOUND)
       
        deleted = self.user_repository.delete(existing.id)
       
        return UserBoundaries.output_boundary(deleted)
 