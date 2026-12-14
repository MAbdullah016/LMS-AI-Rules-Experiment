from users.domain.entities.user import UserEntity
from users.models.user import User as UserModel
 
class UserOperations:
 
    @staticmethod
    def create_user(userentity: UserEntity):
        return UserModel.objects.create_user(
            email=userentity.email,
            name=userentity.name,
            phone_number=userentity.phone_number,
            role_id=userentity.role_id,
        )
 
    @staticmethod
    def get_user_by_id(user_id):
        return UserModel.objects.get(pk=user_id)
 
    @staticmethod
    def get_user_by_email(email):
        return UserModel.objects.get(email=email.strip().lower())
 
    @staticmethod
    def list_users(role_id=None):
        queryset = UserModel.objects.select_related("role").all()
 
        if role_id is not None:
            queryset = queryset.filter(role_id=role_id)
 
        return list(queryset)
 
    @staticmethod
    def list_users_paginated(limit, offset, role_id=None):
        queryset = UserModel.objects.select_related("role").order_by("-created_at", "id")
 
        if role_id is not None:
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
        model.phone_number = userentity.phone_number
        model.role_id = userentity.role_id
 
        model.save(update_fields=["name", "email", "phone_number", "role"])
 
        return model
 
    @staticmethod
    def deactivate_user(user_id):
        model = UserModel.objects.get(pk=user_id)
        model.is_active = False
        model.save(update_fields=["is_active"])
 
        return model
 
    @staticmethod
    def delete_user(user_id):
        model = UserModel.objects.get(pk=user_id)
        deleted_user_id = model.pk
 
        model.delete()
 
        model.pk = deleted_user_id
 
        return model
 