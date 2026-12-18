import unittest

from repo_configuration.config import ConfigurationRepository

from users.domain.application.interfaces.user_data import (
    UserDataInterface,
)
from apps.backend.exception_handler.exceptions.exception.create_user import (
    CreateUserUseCase,
)
from user_authentication.domain.application.usecases.authenticate_user import (
    AuthenticateUserUseCase,
)
from users.infrastructure.error_list.user_validation_error import (
    UserValidationError,
)


class AuthenticateUserUseCaseTests(unittest.TestCase):

    def setUp(self):
        # Same convention as users/ and branches/ — see
        # MODULE_ARCHITECTURE.md's "Repository backend selection"
        # section.
        ConfigurationRepository.reset_memory_repositories()

        self.repository = ConfigurationRepository.user_repository()
        self.role_repository = ConfigurationRepository.role_repository()

        self.active_user = CreateUserUseCase(
            self.repository,
            self.role_repository,
        ).execute(
            UserDataInterface(
                name="Fatima Rahman",
                email="admin@studio.com",
                password="Admin@123",
                role="ADMIN",
            )
        )

        self.use_case = AuthenticateUserUseCase(
            self.repository
        )

    def test_succeeds_with_correct_credentials(self):
        user = self.use_case.execute(
            email="admin@studio.com",
            password="Admin@123",
        )

        self.assertEqual(
            user.id,
            self.active_user.id,
        )

    def test_login_updates_last_login(self):
        self.assertIsNone(
            self.active_user.last_login
        )

        self.use_case.execute(
            email="admin@studio.com",
            password="Admin@123",
        )

        refreshed = self.repository.get_by_id(
            self.active_user.id
        )

        self.assertIsNotNone(
            refreshed.last_login
        )

    def test_fails_with_wrong_password(self):
        with self.assertRaises(UserValidationError):
            self.use_case.execute(
                email="admin@studio.com",
                password="WrongPassword@123",
            )

    def test_fails_for_unknown_email(self):
        with self.assertRaises(UserValidationError):
            self.use_case.execute(
                email="nobody@studio.com",
                password="Admin@123",
            )

    def test_fails_for_inactive_account(self):
        self.repository.delete(
            self.active_user.id
        )

        with self.assertRaises(UserValidationError):
            self.use_case.execute(
                email="admin@studio.com",
                password="Admin@123",
            )

    def test_email_matching_is_case_insensitive(self):
        user = self.use_case.execute(
            email="ADMIN@STUDIO.COM",
            password="Admin@123",
        )

        self.assertEqual(
            user.id,
            self.active_user.id,
        )

    def test_fails_for_empty_email(self):
        with self.assertRaises(UserValidationError):
            self.use_case.execute(
                email="",
                password="Admin@123",
            )

    def test_fails_for_none_email(self):
        with self.assertRaises(UserValidationError):
            self.use_case.execute(
                email=None,
                password="Admin@123",
            )

    def test_fails_for_whitespace_email(self):
        with self.assertRaises(UserValidationError):
            self.use_case.execute(
                email="   ",
                password="Admin@123",
            )

    def test_fails_for_empty_password(self):
        with self.assertRaises(UserValidationError):
            self.use_case.execute(
                email="admin@studio.com",
                password="",
            )

    def test_fails_for_none_password(self):
        with self.assertRaises(UserValidationError):
            self.use_case.execute(
                email="admin@studio.com",
                password=None,
            )

    def test_fails_for_whitespace_password(self):
        with self.assertRaises(UserValidationError):
            self.use_case.execute(
                email="admin@studio.com",
                password="   ",
            )

    def test_fails_for_invalid_email_format(self):
        with self.assertRaises(UserValidationError):
            self.use_case.execute(
                email="@admin",
                password="Admin@123",
            )

    def test_fails_for_email_with_spaces(self):
        with self.assertRaises(UserValidationError):
            self.use_case.execute(
                email="admin @studio.com",
                password="Admin@123",
            )

    def test_fails_for_email_with_newline(self):
        with self.assertRaises(UserValidationError):
            self.use_case.execute(
                email="admin\n@studio.com",
                password="Admin@123",
            )

    def test_fails_for_email_with_tab(self):
        with self.assertRaises(UserValidationError):
            self.use_case.execute(
                email="admin\t@studio.com",
                password="Admin@123",
            )

    def test_fails_for_long_email(self):
        long_email = (
            "a" * 256
            + "@studio.com"
        )

        with self.assertRaises(UserValidationError):
            self.use_case.execute(
                email=long_email,
                password="Admin@123",
            )

    def test_fails_for_password_with_spaces(self):
        with self.assertRaises(UserValidationError):
            self.use_case.execute(
                email="admin@studio.com",
                password="Admin @123",
            )

    def test_fails_for_password_with_newline(self):
        with self.assertRaises(UserValidationError):
            self.use_case.execute(
                email="admin@studio.com",
                password="Admin\n@123",
            )

    def test_fails_for_password_with_tab(self):
        with self.assertRaises(UserValidationError):
            self.use_case.execute(
                email="admin@studio.com",
                password="Admin\t@123",
            )

    def test_fails_for_password_without_required_structure(self):
        with self.assertRaises(UserValidationError):
            self.use_case.execute(
                email="admin@studio.com",
                password="password",
            )

    def test_fails_for_numeric_email(self):
        with self.assertRaises(UserValidationError):
            self.use_case.execute(
                email=123,
                password="Admin@123",
            )

    def test_fails_for_email_with_list_type(self):
        with self.assertRaises(UserValidationError):
            self.use_case.execute(
                email=["admin@studio.com"],
                password="Admin@123",
            )

    def test_fails_for_email_with_dict_type(self):
        with self.assertRaises(UserValidationError):
            self.use_case.execute(
                email={"email": "admin@studio.com"},
                password="Admin@123",
            )

    def test_fails_for_email_with_boolean_type(self):
        with self.assertRaises(UserValidationError):
            self.use_case.execute(
                email=True,
                password="Admin@123",
            )

    def test_fails_for_email_with_float_type(self):
        with self.assertRaises(UserValidationError):
            self.use_case.execute(
                email=123.45,
                password="Admin@123",
            )


if __name__ == "__main__":
    unittest.main()