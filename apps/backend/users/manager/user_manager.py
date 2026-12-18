
from django.contrib.auth.base_user import BaseUserManager

from user_role.models.user_role import UserRole as UserRoleModel


class UserManager(BaseUserManager):

    DEFAULT_LEARNER_ROLE_ID = 3

    def _resolve_role_id(self, role_id):
        if role_id is None:
            role_id = self.DEFAULT_LEARNER_ROLE_ID

        if isinstance(role_id, UserRoleModel):
            return role_id

        return UserRoleModel.objects.get(pk=role_id)

    def get_queryset(self):
        return super().get_queryset().select_related("role")

    def create_user(self, email, name, phone, password=None, role_id=None, **extra_fields):
        email = self.normalize_email(email)
        user = self.model(
            email=email,
            name=name,
            phone=phone,
            role=self._resolve_role_id(role_id),
            **extra_fields,
        )

        if password is None:
            user.set_unusable_password()
        else:
            user.set_password(password)

        user.save(using=self._db)
        return user

    def create_superuser(self, email, name, phone, password=None, **extra_fields):
        extra_fields.setdefault("role_id", 1)
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        return self.create_user(
            email,
            name,
            phone,
            password,
            **extra_fields,
        )