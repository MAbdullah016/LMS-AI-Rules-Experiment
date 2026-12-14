
import unittest

from repo_configuration.config import ConfigurationRepository
from common.exceptions.validation_error import ValidationError
from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.create_user import CreateUserUseCase
from user_role.domain.entities.user_role import UserRoleEntity
from user_authentication.domain.application.interfaces.user_authentication_data import UserAuthenticationDataInterface
from user_authentication.domain.application.interfaces.message_data import MessageDataInterface
from user_authentication.domain.application.usecases.create_password import CreatePasswordUseCase
from users.infrastructure.error_list.user_error_list import UserErrorList


class CreatePasswordUseCaseTests(unittest.TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()

        self.user_repository = ConfigurationRepository.user_repository()
        self.authentication_repository = ConfigurationRepository.user_authentication_repository()
        self.role_repository = ConfigurationRepository.role_repository()

        # Create user role
        self.role = self.role_repository.create(
            UserRoleEntity(
                code="LEARNER",
                label="Learner",
            )
        )

        # Create user without password
        self.user = CreateUserUseCase(
            self.user_repository,
            self.role_repository,
        ).create_user(
            UserDataInterface(
                name="Fatima Rahman",
                email="fatima@studio.com",
                phone_number="+923001234567",
                role_id=self.role.id,
                is_active=True,
            )
        )

        # Generate password setup token
        self.token = self.authentication_repository.generate_password_setup_token(
            self.user.id,
            "PASSWORD_SETUP",
        )

        self.use_case = CreatePasswordUseCase(
            self.user_repository,
            self.authentication_repository,
        )

    def create_password(
        self,
        token=None,
        password="Admin@123",
        confirm_password="Admin@123",
    ):
        return self.use_case.create_password(
            UserAuthenticationDataInterface(
                token=self.token if token is None else token,
                password=password,
                confirm_password=confirm_password,
            )
        )

    # --------------------------------------------------
    # Successful password creation
    # --------------------------------------------------

    def test_creates_password_successfully(self):
        self.create_password()

        self.assertTrue(
            self.authentication_repository.has_password(self.user.id)
        )

    def test_returns_message_data_interface(self):
        message_data, user = self.create_password()

        self.assertIsInstance(message_data, MessageDataInterface)

    def test_returns_correct_success_message(self):
        message_data, user = self.create_password()

        self.assertEqual(
            message_data.message,
            UserErrorList.PASSWORD_CREATED_SUCCESS,
        )

    def test_returns_user_data(self):
        message_data, user = self.create_password()

        self.assertIsInstance(user, UserDataInterface)

        self.assertEqual(
            user.id,
            self.user.id,
        )

    def test_returns_correct_user_details(self):
        message_data, user = self.create_password()

        self.assertEqual(user.id, self.user.id)
        self.assertEqual(user.name, "Fatima Rahman")
        self.assertEqual(user.email, "fatima@studio.com")

    def test_stores_password_successfully(self):
        self.create_password()

        self.assertTrue(
            self.authentication_repository.has_password(self.user.id)
        )

    def test_marks_password_setup_token_as_used(self):
        self.create_password()

        user_id = self.authentication_repository.get_valid_user_id(
            self.token,
            "PASSWORD_SETUP",
        )

        self.assertIsNone(user_id)

    # --------------------------------------------------
    # Token validation
    # --------------------------------------------------

    def test_fails_for_missing_token(self):
        with self.assertRaises(ValidationError):
            self.create_password(token=None)

    def test_fails_for_empty_token(self):
        with self.assertRaises(ValidationError):
            self.create_password(token="")

    def test_fails_for_whitespace_token(self):
        with self.assertRaises(ValidationError):
            self.create_password(token="   ")

    def test_fails_for_invalid_token(self):
        with self.assertRaises(ValidationError):
            self.create_password(token="invalid-token")

    def test_fails_for_token_with_wrong_purpose(self):
        reset_token = self.authentication_repository.generate_password_setup_token(
            self.user.id,
            "PASSWORD_RESET",
        )

        with self.assertRaises(ValidationError):
            self.create_password(token=reset_token)

    def test_fails_when_token_has_already_been_used(self):
        self.create_password()

        with self.assertRaises(ValidationError):
            self.create_password()

    # --------------------------------------------------
    # Password required validation
    # --------------------------------------------------

    def test_fails_for_missing_password(self):
        with self.assertRaises(ValidationError):
            self.create_password(password=None)

    def test_fails_for_empty_password(self):
        with self.assertRaises(ValidationError):
            self.create_password(password="")

    def test_fails_for_missing_confirm_password(self):
        with self.assertRaises(ValidationError):
            self.create_password(confirm_password=None)

    def test_fails_for_empty_confirm_password(self):
        with self.assertRaises(ValidationError):
            self.create_password(confirm_password="")

    def test_fails_when_both_password_fields_are_missing(self):
        with self.assertRaises(ValidationError):
            self.create_password(
                password=None,
                confirm_password=None,
            )

    # --------------------------------------------------
    # Password confirmation validation
    # --------------------------------------------------

    def test_fails_when_passwords_do_not_match(self):
        with self.assertRaises(ValidationError):
            self.create_password(
                password="Admin@123",
                confirm_password="Admin@456",
            )

    def test_accepts_matching_passwords(self):
        self.create_password(
            password="Admin@123",
            confirm_password="Admin@123",
        )

        self.assertTrue(
            self.authentication_repository.has_password(self.user.id)
        )

    # --------------------------------------------------
    # Password type validation
    # --------------------------------------------------

    def test_fails_for_numeric_password(self):
        with self.assertRaises(ValidationError):
            self.create_password(password=12345678)

    def test_fails_for_boolean_password(self):
        with self.assertRaises(ValidationError):
            self.create_password(password=True)

    def test_fails_for_list_password(self):
        with self.assertRaises(ValidationError):
            self.create_password(password=["Admin@123"])

    def test_fails_for_dictionary_password(self):
        with self.assertRaises(ValidationError):
            self.create_password(password={"password": "Admin@123"})

    def test_fails_for_float_password(self):
        with self.assertRaises(ValidationError):
            self.create_password(password=123.45)

    def test_fails_for_numeric_confirm_password(self):
        with self.assertRaises(ValidationError):
            self.create_password(confirm_password=12345678)

    def test_fails_for_boolean_confirm_password(self):
        with self.assertRaises(ValidationError):
            self.create_password(confirm_password=True)

    # --------------------------------------------------
    # Password length validation
    # --------------------------------------------------

    def test_fails_for_password_shorter_than_minimum_length(self):
        with self.assertRaises(ValidationError):
            self.create_password(
                password="Ab@123",
                confirm_password="Ab@123",
            )

    # --------------------------------------------------
    # Password structure validation
    # --------------------------------------------------

    def test_fails_for_password_without_uppercase(self):
        with self.assertRaises(ValidationError):
            self.create_password(
                password="admin@123",
                confirm_password="admin@123",
            )

    def test_fails_for_password_without_lowercase(self):
        with self.assertRaises(ValidationError):
            self.create_password(
                password="ADMIN@123",
                confirm_password="ADMIN@123",
            )

    def test_fails_for_password_without_digit(self):
        with self.assertRaises(ValidationError):
            self.create_password(
                password="Admin@Pass",
                confirm_password="Admin@Pass",
            )

    def test_fails_for_password_without_special_character(self):
        with self.assertRaises(ValidationError):
            self.create_password(
                password="AdminPass123",
                confirm_password="AdminPass123",
            )

    # --------------------------------------------------
    # Password whitespace validation
    # --------------------------------------------------

    def test_fails_for_password_with_spaces(self):
        with self.assertRaises(ValidationError):
            self.create_password(
                password="Admin @123",
                confirm_password="Admin @123",
            )

    def test_fails_for_password_with_newline(self):
        with self.assertRaises(ValidationError):
            self.create_password(
                password="Admin\n@123",
                confirm_password="Admin\n@123",
            )

    def test_fails_for_password_with_tab(self):
        with self.assertRaises(ValidationError):
            self.create_password(
                password="Admin\t@123",
                confirm_password="Admin\t@123",
            )

    # --------------------------------------------------
    # Existing password validation
    # --------------------------------------------------

    def test_fails_when_password_is_already_set(self):
        self.authentication_repository.set_password(
            self.user.id,
            "Existing@123",
        )

        # Generate another valid setup token
        new_token = self.authentication_repository.generate_password_setup_token(
            self.user.id,
            "PASSWORD_SETUP",
        )

        with self.assertRaises(ValidationError):
            self.create_password(token=new_token)

    def test_does_not_replace_existing_password(self):
        self.authentication_repository.set_password(
            self.user.id,
            "Existing@123",
        )

        new_token = self.authentication_repository.generate_password_setup_token(
            self.user.id,
            "PASSWORD_SETUP",
        )

        with self.assertRaises(ValidationError):
            self.create_password(token=new_token)

        self.assertTrue(
            self.authentication_repository.has_password(self.user.id)
        )


if __name__ == "__main__":
    unittest.main()
