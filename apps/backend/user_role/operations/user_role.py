from user_role.models.user_role import UserRole as UserRoleModel
 
 
class UserRoleOperations:
 
    @staticmethod
    def get_role_by_code(code):
        return UserRoleModel.objects.get(code=code)
 
    @staticmethod
    def get_role_by_id(role_id):
        return UserRoleModel.objects.get(pk=role_id)
 
    @staticmethod
    def list_roles():
        return list(UserRoleModel.objects.all())
 
    @staticmethod
    def create_role(role_entity):
        return UserRoleModel.objects.create(
            code=role_entity.code,
            label=role_entity.label,
        )
 
    @staticmethod
    def update_role(role_entity):
        role = UserRoleModel.objects.get(pk=role_entity.id)
 
        role.code = role_entity.code
        role.label = role_entity.label
 
        role.save()
 
        return role
 
    @staticmethod
    def delete_role(role_id):
        role = UserRoleModel.objects.get(pk=role_id)
        role.delete()
        return role