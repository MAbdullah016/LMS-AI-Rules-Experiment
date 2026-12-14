import unittest

from repo_configuration.config import ConfigurationRepository
from common.exceptions.validation_error import ValidationError
from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.create_user import CreateUserUseCase
from user_role.domain.entities.user_role import UserRoleEntity
from user_authentication.domain.application.interfaces.user_authentication_data import UserAuthenticationDataInterface
from user_authentication.domain.application.usecases.authenticate_user import AuthenticateUserUseCase
from users.infrastructure.error_list.user_error_list import UserErrorList


class AuthenticateUserUseCaseTests(unittest.TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()

        self.user_repository = ConfigurationRepository.user_repository()
        self.authentication_repository = ConfigurationRepository.user_authentication_repository()
        self.role_repository = ConfigurationRepository.role_repository()

        self.admin_role = self.role_repository.create(
            UserRoleEntity(
                code="ADMIN",
                label="Administrator",
            )
        )

        self.active_user = CreateUserUseCase(
            self.user_repository,
            self.role_repository,
        ).create_user(
            UserDataInterface(
                name="Fatima Rahman",
                email="admin@studio.com",
                phone_number="+923001234567",
                role_id=self.admin_role.id,
                is_active=True,
            )
        )

        self.authentication_repository.set_password(
            self.active_user.id,
            "Admin@123",
        )

        self.inactive_user = CreateUserUseCase(
            self.user_repository,
            self.role_repository,
        ).create_user(
            UserDataInterface(
                name="Inactive User",
                email="inactive@studio.com",
                phone_number="+923001234568",
                role_id=self.admin_role.id,
                is_active=False,
            )
        )

        self.use_case = AuthenticateUserUseCase(
            self.user_repository,
            self.authentication_repository,
        )

    def authenticate(self, identifier="admin@studio.com", password="Admin@123"):
        return self.use_case.authenticate_user(
            UserAuthenticationDataInterface(
                identifier=identifier,
                password=password,
            )
        )

    # --------------------------------------------------
    # Successful authentication
    # --------------------------------------------------

    def test_succeeds_with_correct_credentials(self):
        user = self.authenticate()

        self.assertEqual(user.id, self.active_user.id)

    def test_returns_user_data_interface(self):
        user = self.authenticate()

        self.assertIsInstance(user, UserDataInterface)

    def test_returns_correct_user_details(self):
        user = self.authenticate()

        self.assertEqual(user.id, self.active_user.id)
        self.assertEqual(user.name, "Fatima Rahman")
        self.assertEqual(user.email, "admin@studio.com")
        self.assertEqual(user.role_id, self.admin_role.id)

    def test_email_matching_is_case_insensitive(self):
        user = self.authenticate(identifier="ADMIN@STUDIO.COM")

        self.assertEqual(user.id, self.active_user.id)

    def test_login_updates_last_login(self):
        self.assertIsNone(self.active_user.last_login)

        self.authenticate()

        refreshed_user = self.user_repository.get_by_id(
            self.active_user.id
        )

        self.assertIsNotNone(refreshed_user.last_login)

    # --------------------------------------------------
    # Invalid credentials
    # --------------------------------------------------

    def test_fails_with_wrong_password(self):
        with self.assertRaises(ValidationError):
            self.authenticate(password="WrongPassword@123")

    def test_fails_for_unknown_email(self):
        with self.assertRaises(ValidationError):
            self.authenticate(identifier="nobody@studio.com")

    def test_fails_for_inactive_account(self):
        with self.assertRaises(ValidationError):
            self.authenticate(identifier="inactive@studio.com")

    def test_does_not_update_last_login_for_wrong_password(self):
        with self.assertRaises(ValidationError):
            self.authenticate(password="WrongPassword@123")

        refreshed_user = self.user_repository.get_by_id(
            self.active_user.id
        )

        self.assertIsNone(refreshed_user.last_login)

    def test_does_not_update_last_login_for_inactive_account(self):
        with self.assertRaises(ValidationError):
            self.authenticate(identifier="inactive@studio.com")

        refreshed_user = self.user_repository.get_by_id(
            self.inactive_user.id
        )

        self.assertIsNone(refreshed_user.last_login)

    # --------------------------------------------------
    # Identifier validation
    # --------------------------------------------------

    def test_fails_for_empty_identifier(self):
        with self.assertRaises(ValidationError):
            self.authenticate(identifier="")

    def test_fails_for_none_identifier(self):
        with self.assertRaises(ValidationError):
            self.authenticate(identifier=None)

    def test_fails_for_whitespace_identifier(self):
        with self.assertRaises(ValidationError):
            self.authenticate(identifier="   ")

    def test_fails_for_numeric_identifier(self):
        with self.assertRaises(ValidationError):
            self.authenticate(identifier=123)

    def test_fails_for_boolean_identifier(self):
        with self.assertRaises(ValidationError):
            self.authenticate(identifier=True)

    def test_fails_for_list_identifier(self):
        with self.assertRaises(ValidationError):
            self.authenticate(identifier=["admin@studio.com"])

    def test_fails_for_dictionary_identifier(self):
        with self.assertRaises(ValidationError):
            self.authenticate(identifier={"email": "admin@studio.com"})

    def test_fails_for_float_identifier(self):
        with self.assertRaises(ValidationError):
            self.authenticate(identifier=123.45)

    # --------------------------------------------------
    # Password validation
    # --------------------------------------------------

    def test_fails_for_empty_password(self):
        with self.assertRaises(ValidationError):
            self.authenticate(password="")

    def test_fails_for_none_password(self):
        with self.assertRaises(ValidationError):
            self.authenticate(password=None)

    def test_fails_for_whitespace_password(self):
        with self.assertRaises(ValidationError):
            self.authenticate(password="   ")

    def test_fails_for_numeric_password(self):
        with self.assertRaises(ValidationError):
            self.authenticate(password=12345678)

    def test_fails_for_boolean_password(self):
        with self.assertRaises(ValidationError):
            self.authenticate(password=True)

    def test_fails_for_list_password(self):
        with self.assertRaises(ValidationError):
            self.authenticate(password=["Admin@123"])

    def test_fails_for_dictionary_password(self):
        with self.assertRaises(ValidationError):
            self.authenticate(password={"password": "Admin@123"})

    def test_fails_for_float_password(self):
        with self.assertRaises(ValidationError):
            self.authenticate(password=123.45)

    def test_fails_for_password_shorter_than_minimum_length(self):
        with self.assertRaises(ValidationError):
            self.authenticate(password="Ad@123")

    def test_fails_for_password_with_spaces(self):
        with self.assertRaises(ValidationError):
            self.authenticate(password="Admin @123")

    def test_fails_for_password_with_newline(self):
        with self.assertRaises(ValidationError):
            self.authenticate(password="Admin\n@123")

    def test_fails_for_password_with_tab(self):
        with self.assertRaises(ValidationError):
            self.authenticate(password="Admin\t@123")

    def test_fails_for_password_without_uppercase(self):
        with self.assertRaises(ValidationError):
            self.authenticate(password="admin@123")

    def test_fails_for_password_without_lowercase(self):
        with self.assertRaises(ValidationError):
            self.authenticate(password="ADMIN@123")

    def test_fails_for_password_without_digit(self):
        with self.assertRaises(ValidationError):
            self.authenticate(password="Admin@Pass")

    def test_fails_for_password_without_special_character(self):
        with self.assertRaises(ValidationError):
            self.authenticate(password="AdminPass123")


if __name__ == "__main__":
    unittest.main()