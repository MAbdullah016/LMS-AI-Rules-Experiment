
import unittest

from repo_configuration.config import ConfigurationRepository

from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.create_user import CreateUserUseCase
from user_role.domain.entities.user_role import UserRoleEntity

from user_authentication.domain.application.interfaces.user_authentication_data import (
    UserAuthenticationDataInterface,
)
from user_authentication.domain.application.interfaces.login_data import LoginDataInterface
from user_authentication.domain.application.usecases.login_user import LoginUserUseCase

from common.exceptions.validation_error import ValidationError


class LoginUserUseCaseTests(unittest.TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()

        self.user_repository = ConfigurationRepository.user_repository()
        self.authentication_repository = ConfigurationRepository.user_authentication_repository()
        self.user_role_repository = ConfigurationRepository.role_repository()

        self.role_ids = {}

        for code, label in (
            ("ADMIN", "Administrator"),
            ("INSTRUCTOR", "Instructor"),
            ("LEARNER", "Learner"),
        ):
            role = self.user_role_repository.create(
                UserRoleEntity(id=None, code=code, label=label)
            )
            self.role_ids[code] = role.id

        self.create_user_use_case = CreateUserUseCase(
            self.user_repository,
            self.user_role_repository,
        )

        self.use_case = LoginUserUseCase(
            self.user_repository,
            self.authentication_repository,
            self.user_role_repository,
        )

        self.password = "Password@123"

        self.user = self.create_user_use_case.create_user(
            UserDataInterface(
                name="Fatima Rahman",
                email="fatima@studio.com",
                phone_number="+923012345678",
                role_id=self.role_ids["LEARNER"],
            )
        )

        self.authentication_repository.set_password(
            self.user.id,
            self.password,
        )

    # --------------------------------------------------
    # Successful Login
    # --------------------------------------------------

    def test_login_successfully(self):
        login_data, user = self.use_case.login(
            UserAuthenticationDataInterface(
                identifier="fatima@studio.com",
                password=self.password,
            )
        )

        self.assertIsInstance(login_data, LoginDataInterface)
        self.assertIsInstance(user, UserDataInterface)

    def test_returns_access_token(self):
        login_data, user = self.use_case.login(
            UserAuthenticationDataInterface(
                identifier="fatima@studio.com",
                password=self.password,
            )
        )

        self.assertIsNotNone(login_data.access)
        self.assertTrue(login_data.access)

    def test_returns_refresh_token(self):
        login_data, user = self.use_case.login(
            UserAuthenticationDataInterface(
                identifier="fatima@studio.com",
                password=self.password,
            )
        )

        self.assertIsNotNone(login_data.refresh)
        self.assertTrue(login_data.refresh)

    def test_returns_token_expiry(self):
        login_data, user = self.use_case.login(
            UserAuthenticationDataInterface(
                identifier="fatima@studio.com",
                password=self.password,
            )
        )

        self.assertIsInstance(login_data.expires_in, int)
        self.assertGreater(login_data.expires_in, 0)

    def test_returns_correct_user_id(self):
        login_data, user = self.use_case.login(
            UserAuthenticationDataInterface(
                identifier="fatima@studio.com",
                password=self.password,
            )
        )

        self.assertEqual(login_data.user_id, self.user.id)
        self.assertEqual(user.id, self.user.id)

    def test_returns_correct_user_name(self):
        login_data, user = self.use_case.login(
            UserAuthenticationDataInterface(
                identifier="fatima@studio.com",
                password=self.password,
            )
        )

        self.assertEqual(login_data.name, "Fatima Rahman")
        self.assertEqual(user.name, "Fatima Rahman")

    def test_returns_correct_user_role(self):
        login_data, user = self.use_case.login(
            UserAuthenticationDataInterface(
                identifier="fatima@studio.com",
                password=self.password,
            )
        )

        self.assertEqual(login_data.role, "Learner")

    def test_updates_last_login(self):
        self.assertIsNone(
            self.user_repository.get_by_id(self.user.id).last_login
        )

        self.use_case.login(
            UserAuthenticationDataInterface(
                identifier="fatima@studio.com",
                password=self.password,
            )
        )

        updated_user = self.user_repository.get_by_id(self.user.id)

        self.assertIsNotNone(updated_user.last_login)

    def test_generated_access_token_belongs_to_logged_in_user(self):
        login_data, user = self.use_case.login(
            UserAuthenticationDataInterface(
                identifier="fatima@studio.com",
                password=self.password,
            )
        )

        verified_user_id = self.authentication_repository.verify_access_token(
            login_data.access
        )

        self.assertEqual(verified_user_id, self.user.id)

    # --------------------------------------------------
    # Invalid Credentials
    # --------------------------------------------------

    def test_rejects_incorrect_password(self):
        with self.assertRaises(ValidationError):
            self.use_case.login(
                UserAuthenticationDataInterface(
                    identifier="fatima@studio.com",
                    password="WrongPassword@123",
                )
            )

    def test_rejects_missing_identifier(self):
        with self.assertRaises(ValidationError):
            self.use_case.login(
                UserAuthenticationDataInterface(
                    identifier=None,
                    password=self.password,
                )
            )

    def test_rejects_missing_password(self):
        with self.assertRaises(ValidationError):
            self.use_case.login(
                UserAuthenticationDataInterface(
                    identifier="fatima@studio.com",
                    password=None,
                )
            )

    def test_rejects_empty_identifier(self):
        with self.assertRaises(ValidationError):
            self.use_case.login(
                UserAuthenticationDataInterface(
                    identifier="",
                    password=self.password,
                )
            )

    def test_rejects_empty_password(self):
        with self.assertRaises(ValidationError):
            self.use_case.login(
                UserAuthenticationDataInterface(
                    identifier="fatima@studio.com",
                    password="",
                )
            )

    # --------------------------------------------------
    # Account Status
    # --------------------------------------------------

    def test_rejects_inactive_user(self):
        inactive_user = self.create_user_use_case.create_user(
            UserDataInterface(
                name="Inactive User",
                email="inactive@studio.com",
                phone_number="+923012345679",
                role_id=self.role_ids["LEARNER"],
                is_active=False,
            )
        )

        self.authentication_repository.set_password(
            inactive_user.id,
            self.password,
        )

        with self.assertRaises(ValidationError):
            self.use_case.login(
                UserAuthenticationDataInterface(
                    identifier="inactive@studio.com",
                    password=self.password,
                )
            )

    def test_rejects_unknown_email(self):
        with self.assertRaises(ValidationError):
            self.use_case.login(
                UserAuthenticationDataInterface(
                    identifier="unknown@studio.com",
                    password=self.password,
                )
            )

    # --------------------------------------------------
    # Cleanup
    # --------------------------------------------------

    def tearDown(self):
        ConfigurationRepository.reset_memory_repositories()


if __name__ == "__main__":
    unittest.main()
