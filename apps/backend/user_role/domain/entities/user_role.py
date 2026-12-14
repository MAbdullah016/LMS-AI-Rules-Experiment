from common.exceptions.validation_error import ValidationError
from users.infrastructure.error_list.user_error_list import UserErrorList


class UserRoleEntity:
    MAX_CODE_LENGTH = 50
    MAX_LABEL_LENGTH = 100

    def __init__(self, id=None, code=None, label=None):
        self.id = id
        self.code = code
        self.label = label

    # ID
    def get_id(self):
        return self._id

    def set_id(self, value):
        if value is not None and (
            isinstance(value, bool) or not isinstance(value, int)
        ):
            ValidationError.raise_error(
                UserErrorList.ROLE_ID_INVALID_TYPE
            )

        if value is not None and value <= 0:
            ValidationError.raise_error(
                UserErrorList.ROLE_ID_INVALID
            )

        self._id = value

    id = property(get_id, set_id)

    # CODE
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

    # LABEL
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