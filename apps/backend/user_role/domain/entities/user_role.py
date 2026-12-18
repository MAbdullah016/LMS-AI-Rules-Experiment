"""
UserRoleEntity — the domain's representation of a role in the system.

The UserRole enum lives in this module because role validity belongs to the
user_role module.

Roles in this system are a fixed set:

- ADMIN
- LEARNER
- INSTRUCTOR

They are not admin-editable data, so there are no CreateUserRole,
UpdateUserRole, or DeleteUserRole use cases.

UserRoleEntity follows the same get_x()/set_x() pattern used by
UserEntity. The code getter returns the plain role code string rather
than the UserRole enum member.
"""

from common.exceptions.validation_error import ValidationError
from users.infrastructure.error_list.user_error_list import UserErrorList


class UserRoleEntity:
    MAX_CODE_LENGTH = 50
    MAX_LABEL_LENGTH = 100

    def __init__(self, id=None, code=None, label=None):
        self.id = id
        self.code = code
        self.label = label

    def get_id(self):
        return self._id

    def set_id(self, value):
        self._id = value

    id = property(get_id, set_id)

    def get_code(self) -> str:
        return self._code

    def set_code(self, value) -> None:
        if value is None:
            ValidationError.raise_error(
                UserErrorList.CODE_REQUIRED
            )

        if not isinstance(value, str):
            ValidationError.raise_error(
                UserErrorList.CODE_UNRECOGNIZED
            )

        value = value.strip().upper()

        if not value:
            ValidationError.raise_error(
                UserErrorList.CODE_REQUIRED
            )

        if len(value) > self.MAX_CODE_LENGTH:
            ValidationError.raise_error(
                UserErrorList.CODE_TOO_LONG
            )

        self._code = value

    code = property(get_code, set_code)

    def get_label(self) -> str:
        return self._label

    def set_label(self, value: str) -> None:
        if value is None or not isinstance(value, str):
            ValidationError.raise_error(
                UserErrorList.LABEL_REQUIRED
            )

        value = value.strip()

        if not value:
            ValidationError.raise_error(
                UserErrorList.LABEL_REQUIRED
            )

        if len(value) > self.MAX_LABEL_LENGTH:
            ValidationError.raise_error(
                UserErrorList.LABEL_TOO_LONG
            )

        self._label = value

    label = property(get_label, set_label)