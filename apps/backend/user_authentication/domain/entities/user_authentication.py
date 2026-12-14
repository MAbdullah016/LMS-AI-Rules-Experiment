
"""
UserAuthenticationEntity represents authentication data in the domain layer.

The entity is independent of Django ORM models and performs
field-level structural validation through its setters.

Business rules such as credential verification, token verification,
password matching and password reset authorization remain in
the appropriate use cases and repositories.
"""

from typing import Optional

from common.exceptions.validation_error import ValidationError
from users.infrastructure.error_list.user_error_list import UserErrorList


__all__ = ["UserAuthenticationEntity"]


class UserAuthenticationEntity:

    MIN_PASSWORD_LENGTH = 8

    def __init__(
        self,
        identifier: Optional[str] = None,
        password: Optional[str] = None,
        confirm_password: Optional[str] = None,
        token: Optional[str] = None,
        user_id: Optional[int] = None,
        is_valid: Optional[bool] = None,
    ):
        self.identifier = identifier
        self.password = password
        self.confirm_password = confirm_password
        self.token = token
        self.user_id = user_id
        self.is_valid = is_valid

    # ------------------------------------------------------------------
    # Identifier
    # ------------------------------------------------------------------

    def get_identifier(self) -> Optional[str]:
        return self._identifier

    def set_identifier(self, value: Optional[str]) -> None:

        if value is None:
            self._identifier = None
            return

        if not isinstance(value, str):
            ValidationError.raise_error(
                UserErrorList.INVALID_CREDENTIALS
            )

        value = value.strip()

        if not value:
            ValidationError.raise_error(
                UserErrorList.INVALID_CREDENTIALS
            )

        if "@" in value:
            value = value.lower()

        self._identifier = value

    identifier = property(get_identifier, set_identifier)

    # ------------------------------------------------------------------
    # Password
    # ------------------------------------------------------------------

    def get_password(self) -> Optional[str]:
        return self._password

    def set_password(self, value: Optional[str]) -> None:

        if value is None:
            self._password = None
            return

        if not isinstance(value, str):
            ValidationError.raise_error(
                UserErrorList.INVALID_PASSWORD_TYPE
            )

        if not value:
            ValidationError.raise_error(
                UserErrorList.PASSWORD_REQUIRED
            )

        if len(value) < self.MIN_PASSWORD_LENGTH:
            ValidationError.raise_error(
                UserErrorList.PASSWORD_TOO_SHORT
            )

        if any(char.isspace() for char in value):
            ValidationError.raise_error(
                UserErrorList.PASSWORD_HAS_SPACES
            )

        if not any(char.isupper() for char in value):
            ValidationError.raise_error(
                UserErrorList.PASSWORD_NEEDS_UPPERCASE
            )

        if not any(char.islower() for char in value):
            ValidationError.raise_error(
                UserErrorList.PASSWORD_NEEDS_LOWERCASE
            )

        if not any(char.isdigit() for char in value):
            ValidationError.raise_error(
                UserErrorList.PASSWORD_NEEDS_DIGIT
            )

        if not any(not char.isalnum() for char in value):
            ValidationError.raise_error(
                UserErrorList.PASSWORD_NEEDS_SPECIAL
            )

        self._password = value

    password = property(get_password, set_password)

    # ------------------------------------------------------------------
    # Confirm Password
    # ------------------------------------------------------------------

    def get_confirm_password(self) -> Optional[str]:
        return self._confirm_password

    def set_confirm_password(self, value: Optional[str]) -> None:

        if value is None:
            self._confirm_password = None
            return

        if not isinstance(value, str):
            ValidationError.raise_error(
                UserErrorList.INVALID_PASSWORD_TYPE
            )

        if not value:
            ValidationError.raise_error(
                UserErrorList.PASSWORD_REQUIRED
            )

        self._confirm_password = value

    confirm_password = property(
        get_confirm_password,
        set_confirm_password
    )

    # ------------------------------------------------------------------
    # Token
    # ------------------------------------------------------------------

    def get_token(self) -> Optional[str]:
        return self._token

    def set_token(self, value: Optional[str]) -> None:

        if value is None:
            self._token = None
            return

        if not isinstance(value, str):
            ValidationError.raise_error(
                UserErrorList.INVALID_CREDENTIALS
            )

        value = value.strip()

        if not value:
            ValidationError.raise_error(
                UserErrorList.INVALID_CREDENTIALS
            )

        self._token = value

    token = property(get_token, set_token)

    # ------------------------------------------------------------------
    # Token
    # ------------------------------------------------------------------

    def get_user_id(self) -> Optional[int]:
        return self._user_id

    def set_user_id(self, value: Optional[int]) -> None:

        if value is None:
            self._user_id = None
            return

        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            ValidationError.raise_error(
                UserErrorList.INVALID_CREDENTIALS
            )

        self._user_id = value

    user_id = property(get_user_id, set_user_id)

    # ------------------------------------------------------------------
    # Is Valid
    # ------------------------------------------------------------------

    def get_is_valid(self) -> Optional[bool]:
        return self._is_valid

    def set_is_valid(self, value: Optional[bool]) -> None:

        if value is None:
            self._is_valid = None
            return

        if not isinstance(value, bool):
            ValidationError.raise_error(
                UserErrorList.INVALID_CREDENTIALS
            )

        self._is_valid = value

    is_valid = property(get_is_valid, set_is_valid)