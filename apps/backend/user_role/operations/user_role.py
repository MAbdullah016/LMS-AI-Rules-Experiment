
from user_role.domain.entities.user_role import UserRoleEntity
from user_role.models.user_role import UserRole as UserRoleModel


class UserRoleOperations:

    @staticmethod
    def create_role(role_entity: UserRoleEntity):
        return UserRoleModel.objects.create(
            code=role_entity.code.strip().upper(),
            label=role_entity.label.strip(),
        )

    @staticmethod
    def get_role_by_code(code: str):
        """Raises UserRoleModel.DoesNotExist if not found."""
        return UserRoleModel.objects.get(code=code.strip().upper())

    @staticmethod
    def get_role_by_id(role_id: int):
        """Raises UserRoleModel.DoesNotExist if not found."""
        return UserRoleModel.objects.get(pk=role_id)

    @staticmethod
    def list_roles():
        return list(UserRoleModel.objects.all())

    @staticmethod
    def update_role(role_entity: UserRoleEntity):
        """Raises UserRoleModel.DoesNotExist if not found."""
        model = UserRoleModel.objects.get(pk=role_entity.id)

        model.code = role_entity.code.strip().upper()
        model.label = role_entity.label.strip()

        model.save()

        return model

    @staticmethod
    def delete_role(role_id: int):
        """Raises UserRoleModel.DoesNotExist if not found."""
        model = UserRoleModel.objects.get(pk=role_id)
        role_id = model.id

        model.delete()
        model.id = role_id

        return model
