from common.exceptions.validation_error import ValidationError
from users.infrastructure.error_list.user_error_list import UserErrorList


class UserAuthenticationEntity:

    def __init__(self, identifier: str = None, password: str = None, confirm_password: str = None):
        self.identifier = identifier
        self.password = password
        self.confirm_password = confirm_password

    # Identifier

    def get_identifier(self):
        return self._identifier

    def set_identifier(self, identifier):
        self._identifier = identifier

    identifier = property(get_identifier, set_identifier)

    # Password

    def get_password(self):
        return self._password

    def set_password(self, password):
        self._password = password

    password = property(get_password, set_password)

    # Confirm Password

    def get_confirm_password(self):
        return self._confirm_password

    def set_confirm_password(self, confirm_password):
        self._confirm_password = confirm_password

    confirm_password = property(get_confirm_password, set_confirm_password)

    # Authentication Validation

    @staticmethod
    def validate_authentication(identifier: str = None, password: str = None, confirm_password: str = None) -> tuple[str, str]:

        # Create Password Validation
        if confirm_password is not None:

            if not isinstance(password, str) or not isinstance(confirm_password, str):
                ValidationError.raise_error(UserErrorList.INVALID_PASSWORD_TYPE)

            if not password or not confirm_password:
                ValidationError.raise_error(UserErrorList.PASSWORD_REQUIRED)

            if password != confirm_password:
                ValidationError.raise_error(UserErrorList.PASSWORD_MISMATCH)

            if len(password) < 8:
                ValidationError.raise_error(UserErrorList.PASSWORD_TOO_SHORT)

            if any(char.isspace() for char in password):
                ValidationError.raise_error(UserErrorList.PASSWORD_HAS_SPACES)

            if not any(char.isupper() for char in password):
                ValidationError.raise_error(UserErrorList.PASSWORD_NEEDS_UPPERCASE)

            if not any(char.islower() for char in password):
                ValidationError.raise_error(UserErrorList.PASSWORD_NEEDS_LOWERCASE)

            if not any(char.isdigit() for char in password):
                ValidationError.raise_error(UserErrorList.PASSWORD_NEEDS_DIGIT)

            if not any(not char.isalnum() for char in password):
                ValidationError.raise_error(UserErrorList.PASSWORD_NEEDS_SPECIAL)

            return password, confirm_password

        # Login Validation
        if not isinstance(identifier, str) or not isinstance(password, str):
            ValidationError.raise_error(UserErrorList.INVALID_CREDENTIALS)

        identifier = identifier.strip()

        if not identifier or not password:
            ValidationError.raise_error(UserErrorList.INVALID_CREDENTIALS)

        if "@" in identifier:
            identifier = identifier.lower()

        return identifier, password