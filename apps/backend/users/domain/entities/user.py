from datetime import datetime
from typing import Optional
import re
 
from common.exceptions.validation_error import ValidationError
from users.infrastructure.error_list.user_error_list import UserErrorList
 
 
__all__ = ["UserEntity"]
 
 
class UserEntity:
 
    MAX_NAME_LENGTH = 50
    MAX_EMAIL_LENGTH = 40
    MAX_PHONE_LENGTH = 16
 
    def __init__(
        self,
        id: Optional[int],
        name: str,
        email: str,
        phone_number: str,
        role_id: int,
        is_active: bool = True,
        last_login: Optional[datetime] = None,
    ):
        self.id = id
        self.name = name
        self.email = email
        self.phone_number = phone_number
        self.role_id = role_id
        self.is_active = is_active
        self.last_login = last_login
 
    # ------------------------------------------------------------------
    # ID
    # ------------------------------------------------------------------
 
    def get_id(self) -> Optional[int]:
        return self._id
 
    def set_id(self, value: Optional[int]) -> None:
        if value is not None:
            if isinstance(value, bool) or not isinstance(value, int):
                ValidationError.raise_error(UserErrorList.USER_ID_INVALID_TYPE)
 
            if value <= 0:
                ValidationError.raise_error(UserErrorList.USER_ID_INVALID)
 
        self._id = value
 
    id = property(get_id, set_id)
 
    # ------------------------------------------------------------------
    # Name
    # ------------------------------------------------------------------
 
    def get_name(self) -> str:
        return self._name
 
    def set_name(self, value: str) -> None:
        if value is None or not isinstance(value, str):
            ValidationError.raise_error(UserErrorList.NAME_REQUIRED)
 
        value = value.strip()
 
        if not value:
            ValidationError.raise_error(UserErrorList.NAME_REQUIRED)
 
        if len(value) > self.MAX_NAME_LENGTH:
            ValidationError.raise_error(UserErrorList.NAME_TOO_LONG)
 
        self._name = value
 
    name = property(get_name, set_name)
 
    # ------------------------------------------------------------------
    # Email
    # ------------------------------------------------------------------
 
    def get_email(self) -> str:
        return self._email
 
    def set_email(self, value: str) -> None:
        if value is None:
            ValidationError.raise_error(UserErrorList.EMAIL_REQUIRED)
 
        if not isinstance(value, str):
            ValidationError.raise_error(UserErrorList.INVALID_EMAIL_FORMAT)
 
        value = value.strip().lower()
 
        if not value:
            ValidationError.raise_error(UserErrorList.EMAIL_REQUIRED)
 
        if len(value) > self.MAX_EMAIL_LENGTH:
            ValidationError.raise_error(UserErrorList.EMAIL_TOO_LONG)
 
        if value.count("@") != 1:
            ValidationError.raise_error(UserErrorList.INVALID_EMAIL_FORMAT)
 
        local_part, domain = value.split("@")
 
        if not local_part or len(local_part) > 64:
            ValidationError.raise_error(UserErrorList.INVALID_EMAIL_FORMAT)
 
        if local_part.startswith(".") or local_part.endswith(".") or ".." in local_part:
            ValidationError.raise_error(UserErrorList.INVALID_EMAIL_FORMAT)
 
        if not re.fullmatch(r"[a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]+", local_part):
            ValidationError.raise_error(UserErrorList.INVALID_EMAIL_FORMAT)
 
        if not domain or "." not in domain:
            ValidationError.raise_error(UserErrorList.INVALID_EMAIL_FORMAT)
 
        if domain.startswith(".") or domain.endswith(".") or ".." in domain:
            ValidationError.raise_error(UserErrorList.INVALID_EMAIL_FORMAT)
 
        domain_labels = domain.split(".")
 
        for label in domain_labels:
            if (
                not label
                or len(label) > 63
                or label.startswith("-")
                or label.endswith("-")
            ):
                ValidationError.raise_error(UserErrorList.INVALID_EMAIL_FORMAT)
 
            if not re.fullmatch(r"[a-zA-Z0-9-]+", label):
                ValidationError.raise_error(UserErrorList.INVALID_EMAIL_FORMAT)
 
        if not any(char.isalpha() for char in domain_labels[0]):
            ValidationError.raise_error(UserErrorList.INVALID_EMAIL_FORMAT)
 
        top_level_domain = domain_labels[-1]
 
        if len(top_level_domain) < 2 or not top_level_domain.isalpha():
            ValidationError.raise_error(UserErrorList.INVALID_EMAIL_FORMAT)
 
        self._email = value
 
    email = property(get_email, set_email)
 
    # ------------------------------------------------------------------
    # Phone Number
    # ------------------------------------------------------------------
 
    def get_phone_number(self) -> str:
        return self._phone_number
 
    def set_phone_number(self, value: str) -> None:
        if value is None or not isinstance(value, str):
            ValidationError.raise_error(UserErrorList.PHONE_NUMBER_REQUIRED)
 
        value = value.strip()
 
        if not value:
            ValidationError.raise_error(UserErrorList.PHONE_NUMBER_REQUIRED)
 
        normalized_number = re.sub(r"[\s\-()]", "", value)
 
        if normalized_number.startswith("03"):
            normalized_number = "+92" + normalized_number[1:]
 
        elif normalized_number.startswith("92"):
            normalized_number = "+" + normalized_number
 
        elif normalized_number.startswith("3"):
            normalized_number = "+92" + normalized_number
 
        if len(normalized_number) > self.MAX_PHONE_LENGTH:
            ValidationError.raise_error(UserErrorList.INVALID_PHONE_NUMBER)
 
        if not re.fullmatch(r"\+923\d{9}", normalized_number):
            ValidationError.raise_error(UserErrorList.INVALID_PHONE_NUMBER)
 
        self._phone_number = normalized_number
 
    phone_number = property(get_phone_number, set_phone_number)
 
    # ------------------------------------------------------------------
    # Role ID
    # ------------------------------------------------------------------
 
    def get_role_id(self) -> int:
        return self._role_id
 
    def set_role_id(self, value: int) -> None:
        if value is None:
            ValidationError.raise_error(UserErrorList.ROLE_REQUIRED)
 
        if isinstance(value, bool) or not isinstance(value, int):
            ValidationError.raise_error(UserErrorList.ROLE_UNRECOGNIZED)
 
        if value <= 0:
            ValidationError.raise_error(UserErrorList.ROLE_UNRECOGNIZED)
 
        self._role_id = value
 
    role_id = property(get_role_id, set_role_id)
 
    # ------------------------------------------------------------------
    # Is Active
    # ------------------------------------------------------------------
 
    def get_is_active(self) -> bool:
        return self._is_active
 
    def set_is_active(self, value: bool) -> None:
        if not isinstance(value, bool):
            ValidationError.raise_error(UserErrorList.IS_ACTIVE_INVALID)
 
        self._is_active = value
 
    is_active = property(get_is_active, set_is_active)
 
    # ------------------------------------------------------------------
    # Last Login
    # ------------------------------------------------------------------
 
    def get_last_login(self) -> Optional[datetime]:
        return self._last_login
 
    def set_last_login(self, value: Optional[datetime]) -> None:
        if value is not None and not isinstance(value, datetime):
            ValidationError.raise_error(UserErrorList.LAST_LOGIN_INVALID)
 
        self._last_login = value
 
    last_login = property(get_last_login, set_last_login)