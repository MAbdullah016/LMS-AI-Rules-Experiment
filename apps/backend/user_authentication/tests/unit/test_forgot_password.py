
import unittest

from repo_configuration.config import ConfigurationRepository
from common.exceptions.validation_error import ValidationError
from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.create_user import CreateUserUseCase
from user_role.domain.entities.user_role import UserRoleEntity
from user_authentication.domain.application.interfaces.user_authentication_data import UserAuthenticationDataInterface
from user_authentication.domain.application.interfaces.message_data import MessageDataInterface
from user_authentication.domain.application.usecases.forgot_password import ForgotPasswordUseCase
from users.infrastructure.error_list.user_error_list import UserErrorList


class ForgotPasswordUseCaseTests(unittest.TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()

        self.user_repository = ConfigurationRepository.user_repository()
        self.authentication_repository = ConfigurationRepository.user_authentication_repository()
        self.role_repository = ConfigurationRepository.role_repository()

        # Create LEARNER role
        self.role = self.role_repository.create(
            UserRoleEntity(
                code="LEARNER",
                label="Learner",
            )
        )

        # Create active user
        self.active_user = CreateUserUseCase(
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

        self.use_case = ForgotPasswordUseCase(
            self.user_repository,
            self.authentication_repository,
        )

    def forgot_password(self, identifier="fatima@studio.com"):
        return self.use_case.forgot_password(
            UserAuthenticationDataInterface(
                identifier=identifier,
            )
        )

    # --------------------------------------------------
    # Successful forgot password
    # --------------------------------------------------

    def test_sends_password_reset_link_successfully(self):
        result = self.forgot_password()

        self.assertIsInstance(result, MessageDataInterface)

    def test_returns_correct_success_message(self):
        result = self.forgot_password()

        self.assertEqual(
            result.message,
            UserErrorList.PASSWORD_RESET_LINK_SENT,
        )

    def test_generates_password_reset_token(self):
        self.forgot_password()

        user_id = self.authentication_repository.get_valid_user_id(
            self._get_generated_token(),
            "PASSWORD_RESET",
        )

        self.assertEqual(user_id, self.active_user.id)

    def test_generates_token_for_correct_user(self):
        self.forgot_password()

        token = self._get_generated_token()

        user_id = self.authentication_repository.get_valid_user_id(
            token,
            "PASSWORD_RESET",
        )

        self.assertEqual(user_id, self.active_user.id)

    def test_generated_token_has_password_reset_purpose(self):
        self.forgot_password()

        token = self._get_generated_token()

        self.assertIsNotNone(
            self.authentication_repository.get_valid_user_id(
                token,
                "PASSWORD_RESET",
            )
        )

    def test_does_not_create_password_during_forgot_password(self):
        self.forgot_password()

        self.assertFalse(
            self.authentication_repository.has_password(
                self.active_user.id
            )
        )

    # --------------------------------------------------
    # Identifier validation
    # --------------------------------------------------

    def test_fails_for_empty_identifier(self):
        with self.assertRaises(ValidationError):
            self.forgot_password(identifier="")

    def test_fails_for_none_identifier(self):
        with self.assertRaises(ValidationError):
            self.forgot_password(identifier=None)

    def test_fails_for_whitespace_identifier(self):
        with self.assertRaises(ValidationError):
            self.forgot_password(identifier="   ")

    def test_fails_for_numeric_identifier(self):
        with self.assertRaises(ValidationError):
            self.forgot_password(identifier=123)

    def test_fails_for_boolean_identifier(self):
        with self.assertRaises(ValidationError):
            self.forgot_password(identifier=True)

    def test_fails_for_list_identifier(self):
        with self.assertRaises(ValidationError):
            self.forgot_password(identifier=["fatima@studio.com"])

    def test_fails_for_dictionary_identifier(self):
        with self.assertRaises(ValidationError):
            self.forgot_password(
                identifier={"email": "fatima@studio.com"}
            )

    def test_fails_for_float_identifier(self):
        with self.assertRaises(ValidationError):
            self.forgot_password(identifier=123.45)

    # --------------------------------------------------
    # User lookup
    # --------------------------------------------------

    def test_fails_for_unknown_email(self):
        with self.assertRaises(ValidationError):
            self.forgot_password(identifier="unknown@studio.com")

    def test_fails_for_unregistered_email(self):
        with self.assertRaises(ValidationError):
            self.forgot_password(identifier="nobody@studio.com")

    def test_email_matching_is_case_insensitive(self):
        result = self.forgot_password(identifier="FATIMA@STUDIO.COM")

        self.assertIsInstance(result, MessageDataInterface)

    # --------------------------------------------------
    # Token generation
    # --------------------------------------------------

    def test_generates_new_token_for_each_request(self):
        self.forgot_password()
        first_token = self._get_generated_token()

        self.forgot_password()
        second_token = self._get_generated_token()

        self.assertNotEqual(first_token, second_token)

    def test_token_belongs_to_active_user(self):
        self.forgot_password()

        token = self._get_generated_token()

        user_id = self.authentication_repository.get_valid_user_id(
            token,
            "PASSWORD_RESET",
        )

        self.assertEqual(user_id, self.active_user.id)

    # --------------------------------------------------
    # Helpers
    # --------------------------------------------------

    def _get_generated_token(self):
        """
        Retrieve the latest generated PASSWORD_RESET token
        from the memory authentication repository.

        Adjust this helper to match the actual token storage
        structure of your memory repository.
        """
        tokens = self.authentication_repository.tokens

        matching_tokens = [
            token
            for token in tokens
            if token.get("user_id") == self.active_user.id
            and token.get("purpose") == "PASSWORD_RESET"
        ]

        self.assertTrue(matching_tokens)

        return matching_tokens[-1]["token"]


if __name__ == "__main__":
    unittest.main()
