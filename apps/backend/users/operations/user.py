
from users.domain.entities.user import UserEntity
from users.models.user import User as UserModel
from user_role.models.user_role import UserRole as UserRoleModel


class UserOperations:

    @staticmethod
    def create_user(userentity: UserEntity):
        return UserModel.objects.create_user(
            email=userentity.email,
            name=userentity.name,
            phone=userentity.phone,
            role_id=userentity.role_id,
        )

    @staticmethod
    def get_user_by_id(user_id):
        """Raises UserModel.DoesNotExist if not found."""
        return UserModel.objects.get(pk=user_id)

    @staticmethod
    def get_user_by_email(email):
        """Raises UserModel.DoesNotExist if not found."""
        return UserModel.objects.get(email=email.lower())

    @staticmethod
    def list_users(role_id=None):
        queryset = UserModel.objects.all()

        if role_id:
            queryset = queryset.filter(role_id=role_id)

        return list(queryset)

    @staticmethod
    def list_users_paginated(limit, offset, role_id=None):
        queryset = UserModel.objects.select_related("role").order_by(
            "-created_at",
            "id",
        )

        if role_id:
            queryset = queryset.filter(role_id=role_id)

        total = queryset.count()
        models = queryset[offset:offset + limit]

        return list(models), total

    @staticmethod
    def exists_by_role_id(role_id):
        return UserModel.objects.filter(role_id=role_id).exists()

    @staticmethod
    def update_user(userentity: UserEntity):
        model = UserModel.objects.get(pk=userentity.id)

        model.name = userentity.name
        model.email = userentity.email
        model.phone = userentity.phone
        model.is_active = userentity.is_active
        model.role = UserRoleModel.objects.get(pk=userentity.role_id)

        model.save()

        return model

    @staticmethod
    def deactivate_user(user_id):
        """Soft delete only — never hard-deletes a row."""
        model = UserModel.objects.get(pk=user_id)
        model.is_active = False
        model.save(update_fields=["is_active"])

        return model

    @staticmethod
    def delete_user(user_id):
        model = UserModel.objects.get(pk=user_id)
        user_id = model.id
        model.delete()
        model.id = user_id

        return model