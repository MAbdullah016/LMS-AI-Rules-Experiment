
import unittest

from repo_configuration.config import ConfigurationRepository

from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.create_user import CreateUserUseCase
from user_role.domain.entities.user_role import UserRoleEntity

from user_authentication.domain.application.interfaces.user_authentication_data import (
    UserAuthenticationDataInterface,
)
from user_authentication.domain.application.interfaces.message_data import (
    MessageDataInterface,
)
from user_authentication.domain.application.usecases.reset_password import (
    ResetPasswordUseCase,
)

from common.exceptions.validation_error import ValidationError
from users.infrastructure.error_list.user_error_list import UserErrorList


class ResetPasswordUseCaseTests(unittest.TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()

        self.user_repository = ConfigurationRepository.user_repository()
        self.authentication_repository = ConfigurationRepository.user_authentication_repository()
        self.user_role_repository = ConfigurationRepository.role_repository()

        self.role = self.user_role_repository.create(
            UserRoleEntity(
                id=None,
                code="LEARNER",
                label="Learner",
            )
        )

        self.create_user_use_case = CreateUserUseCase(
            self.user_repository,
            self.user_role_repository,
        )

        self.use_case = ResetPasswordUseCase(
            self.authentication_repository
        )

        self.user = self.create_user_use_case.create_user(
            UserDataInterface(
                name="Fatima Rahman",
                email="fatima@studio.com",
                phone_number="+923012345678",
                role_id=self.role.id,
            )
        )

        self.token = self.authentication_repository.generate_password_setup_token(
            self.user.id,
            "PASSWORD_RESET",
        )

        self.new_password = "NewPassword@123"

    # --------------------------------------------------
    # Successful Password Reset
    # --------------------------------------------------

    def test_resets_password_successfully(self):
        message, user = self.use_case.reset_password(
            UserAuthenticationDataInterface(
                token=self.token,
                password=self.new_password,
                confirm_password=self.new_password,
            )
        )

        self.assertIsInstance(message, MessageDataInterface)
        self.assertIsInstance(user, UserDataInterface)

    def test_returns_password_reset_success_message(self):
        message, user = self.use_case.reset_password(
            UserAuthenticationDataInterface(
                token=self.token,
                password=self.new_password,
                confirm_password=self.new_password,
            )
        )

        self.assertEqual(
            message.message,
            UserErrorList.PASSWORD_RESET_SUCCESS,
        )

    def test_returns_correct_user(self):
        message, user = self.use_case.reset_password(
            UserAuthenticationDataInterface(
                token=self.token,
                password=self.new_password,
                confirm_password=self.new_password,
            )
        )

        self.assertEqual(user.id, self.user.id)
        self.assertEqual(user.email, self.user.email)
        self.assertEqual(user.name, self.user.name)

    def test_sets_new_password(self):
        self.use_case.reset_password(
            UserAuthenticationDataInterface(
                token=self.token,
                password=self.new_password,
                confirm_password=self.new_password,
            )
        )

        self.assertTrue(
            self.authentication_repository.has_password(self.user.id)
        )

    def test_new_password_can_be_verified(self):
        self.use_case.reset_password(
            UserAuthenticationDataInterface(
                token=self.token,
                password=self.new_password,
                confirm_password=self.new_password,
            )
        )

        verified_user = self.authentication_repository.verify_password(
            self.user.email,
            self.new_password,
            user_id=self.user.id,
        )

        self.assertIsNotNone(verified_user)
        self.assertEqual(verified_user.id, self.user.id)

    def test_reset_token_is_marked_as_used(self):
        self.use_case.reset_password(
            UserAuthenticationDataInterface(
                token=self.token,
                password=self.new_password,
                confirm_password=self.new_password,
            )
        )

        user_id = self.authentication_repository.get_valid_user_id(
            self.token,
            "PASSWORD_RESET",
        )

        self.assertIsNone(user_id)

    # --------------------------------------------------
    # Token Validation
    # --------------------------------------------------

    def test_rejects_missing_token(self):
        with self.assertRaises(ValidationError):
            self.use_case.reset_password(
                UserAuthenticationDataInterface(
                    token=None,
                    password=self.new_password,
                    confirm_password=self.new_password,
                )
            )

    def test_rejects_empty_token(self):
        with self.assertRaises(ValidationError):
            self.use_case.reset_password(
                UserAuthenticationDataInterface(
                    token="",
                    password=self.new_password,
                    confirm_password=self.new_password,
                )
            )

    def test_rejects_invalid_token(self):
        with self.assertRaises(ValidationError):
            self.use_case.reset_password(
                UserAuthenticationDataInterface(
                    token="invalid_token",
                    password=self.new_password,
                    confirm_password=self.new_password,
                )
            )

    def test_rejects_token_with_wrong_purpose(self):
        wrong_purpose_token = self.authentication_repository.generate_password_setup_token(
            self.user.id,
            "PASSWORD_SETUP",
        )

        with self.assertRaises(ValidationError):
            self.use_case.reset_password(
                UserAuthenticationDataInterface(
                    token=wrong_purpose_token,
                    password=self.new_password,
                    confirm_password=self.new_password,
                )
            )

    def test_rejects_already_used_token(self):
        self.use_case.reset_password(
            UserAuthenticationDataInterface(
                token=self.token,
                password=self.new_password,
                confirm_password=self.new_password,
            )
        )

        with self.assertRaises(ValidationError):
            self.use_case.reset_password(
                UserAuthenticationDataInterface(
                    token=self.token,
                    password=self.new_password,
                    confirm_password=self.new_password,
                )
            )

    # --------------------------------------------------
    # Password Validation
    # --------------------------------------------------

    def test_rejects_missing_password(self):
        with self.assertRaises(ValidationError):
            self.use_case.reset_password(
                UserAuthenticationDataInterface(
                    token=self.token,
                    password=None,
                    confirm_password=self.new_password,
                )
            )

    def test_rejects_missing_confirm_password(self):
        with self.assertRaises(ValidationError):
            self.use_case.reset_password(
                UserAuthenticationDataInterface(
                    token=self.token,
                    password=self.new_password,
                    confirm_password=None,
                )
            )

    def test_rejects_password_mismatch(self):
        with self.assertRaises(ValidationError):
            self.use_case.reset_password(
                UserAuthenticationDataInterface(
                    token=self.token,
                    password=self.new_password,
                    confirm_password="DifferentPassword@123",
                )
            )

    def test_rejects_password_shorter_than_minimum_length(self):
        with self.assertRaises(ValidationError):
            self.use_case.reset_password(
                UserAuthenticationDataInterface(
                    token=self.token,
                    password="Ab@123",
                    confirm_password="Ab@123",
                )
            )

    def test_rejects_password_without_uppercase(self):
        with self.assertRaises(ValidationError):
            self.use_case.reset_password(
                UserAuthenticationDataInterface(
                    token=self.token,
                    password="newpassword@123",
                    confirm_password="newpassword@123",
                )
            )

    def test_rejects_password_without_lowercase(self):
        with self.assertRaises(ValidationError):
            self.use_case.reset_password(
                UserAuthenticationDataInterface(
                    token=self.token,
                    password="NEWPASSWORD@123",
                    confirm_password="NEWPASSWORD@123",
                )
            )

    def test_rejects_password_without_digit(self):
        with self.assertRaises(ValidationError):
            self.use_case.reset_password(
                UserAuthenticationDataInterface(
                    token=self.token,
                    password="NewPassword@ABC",
                    confirm_password="NewPassword@ABC",
                )
            )

    def test_rejects_password_without_special_character(self):
        with self.assertRaises(ValidationError):
            self.use_case.reset_password(
                UserAuthenticationDataInterface(
                    token=self.token,
                    password="NewPassword123",
                    confirm_password="NewPassword123",
                )
            )

    def test_rejects_password_containing_spaces(self):
        with self.assertRaises(ValidationError):
            self.use_case.reset_password(
                UserAuthenticationDataInterface(
                    token=self.token,
                    password="New Password@123",
                    confirm_password="New Password@123",
                )
            )

    # --------------------------------------------------
    # Cleanup
    # --------------------------------------------------

    def tearDown(self):
        ConfigurationRepository.reset_memory_repositories()


if __name__ == "__main__":
    unittest.main()
