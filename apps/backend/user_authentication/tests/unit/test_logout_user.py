
import unittest

from repo_configuration.config import ConfigurationRepository

from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.create_user import CreateUserUseCase
from user_role.domain.entities.user_role import UserRoleEntity

from user_authentication.domain.application.usecases.logout_user import LogoutUserUseCase
from user_authentication.domain.application.interfaces.message_data import MessageDataInterface

from common.exceptions.validation_error import ValidationError
from users.infrastructure.error_list.user_error_list import UserErrorList


class LogoutUserUseCaseTests(unittest.TestCase):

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

        self.use_case = LogoutUserUseCase(
            self.user_repository,
            self.authentication_repository,
        )

        self.user = self.create_user_use_case.create_user(
            UserDataInterface(
                name="Fatima Rahman",
                email="fatima@studio.com",
                phone_number="+923012345678",
                role_id=self.role.id,
            )
        )

        tokens = self.authentication_repository.generate_tokens(
            self.user.id
        )

        self.refresh_token = tokens["refresh"]

    # --------------------------------------------------
    # Successful Logout
    # --------------------------------------------------

    def test_logout_successfully(self):
        message, user = self.use_case.logout(self.refresh_token)

        self.assertIsInstance(message, MessageDataInterface)
        self.assertEqual(user.id, self.user.id)

    def test_logout_returns_success_message(self):
        message, user = self.use_case.logout(self.refresh_token)

        self.assertEqual(message.message, UserErrorList.LOGOUT_SUCCESS)

    def test_logout_returns_correct_user(self):
        message, user = self.use_case.logout(self.refresh_token)

        self.assertEqual(user.id, self.user.id)
        self.assertEqual(user.email, self.user.email)
        self.assertEqual(user.name, self.user.name)

    def test_logout_blacklists_refresh_token(self):
        self.use_case.logout(self.refresh_token)

        user_id = self.authentication_repository.blacklist_refresh_token(
            self.refresh_token
        )

        self.assertIsNone(user_id)

    # --------------------------------------------------
    # Invalid Refresh Token
    # --------------------------------------------------

    def test_rejects_missing_refresh_token(self):
        with self.assertRaises(ValidationError):
            self.use_case.logout(None)

    def test_rejects_empty_refresh_token(self):
        with self.assertRaises(ValidationError):
            self.use_case.logout("")

    def test_rejects_whitespace_refresh_token(self):
        with self.assertRaises(ValidationError):
            self.use_case.logout("   ")

    def test_rejects_invalid_refresh_token(self):
        with self.assertRaises(ValidationError):
            self.use_case.logout("invalid_refresh_token")

    def test_rejects_already_blacklisted_refresh_token(self):
        self.use_case.logout(self.refresh_token)

        with self.assertRaises(ValidationError):
            self.use_case.logout(self.refresh_token)

    # --------------------------------------------------
    # Cleanup
    # --------------------------------------------------

    def tearDown(self):
        ConfigurationRepository.reset_memory_repositories()


if __name__ == "__main__":
    unittest.main()
