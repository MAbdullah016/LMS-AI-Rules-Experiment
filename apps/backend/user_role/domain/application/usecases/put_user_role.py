from user_role.domain.application.interfaces.user_role_data import UserRoleDataInterface
from user_role.domain.application.usecases.boundaries.user_role_boundaries import UserRoleBoundaries
from user_role.domain.application.usecases.get_user_role import GetUserRoleUseCase
from common.exceptions.validation_error import ValidationError
from users.infrastructure.error_list.user_error_list import UserErrorList 

class PutUserRoleUseCase:
 
    def __init__(self, user_role_repository):

        self.user_role_repository = user_role_repository
 
    def put_user_role(self,role_data: UserRoleDataInterface) -> UserRoleDataInterface:
 
        entity = UserRoleBoundaries.input_boundary(role_data)
        existing = GetUserRoleUseCase(self.user_role_repository).get_user_role_by_id(entity.id)
 
        if existing is None:
            ValidationError.raise_error(UserErrorList.ROLE_NOT_FOUND)
 
        role_with_code = GetUserRoleUseCase(self.user_role_repository).get_user_role(entity.code)
 
        if (
            role_with_code is not None
            and role_with_code.id != entity.id):

            ValidationError.raise_error(UserErrorList.ROLE_ALREADY_EXISTS)
 
        updated = self.user_role_repository.update(entity)
 
        result = UserRoleBoundaries.output_boundary(updated)
        return result
 

 