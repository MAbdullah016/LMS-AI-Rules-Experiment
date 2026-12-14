
import unittest

from repo_configuration.config import ConfigurationRepository

from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.create_user import CreateUserUseCase
from user_role.domain.entities.user_role import UserRoleEntity
from user_authentication.domain.application.interfaces.user_authentication_data import UserAuthenticationDataInterface
from user_authentication.domain.application.usecases.verify_password import VerifyPasswordUseCase

from common.exceptions.validation_error import ValidationError


class VerifyPasswordUseCaseTests(unittest.TestCase):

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

        self.use_case = VerifyPasswordUseCase(
            self.authentication_repository
        )

        self.password = "Password@123"

        self.user = self.create_user_use_case.create_user(
            UserDataInterface(
                name="Fatima Rahman",
                email="fatima@studio.com",
                phone_number="+923012345678",
                role_id=self.role.id,
            )
        )

        self.authentication_repository.set_password(
            self.user.id,
            self.password,
        )

    # --------------------------------------------------
    # Successful Password Verification
    # --------------------------------------------------

    def test_verifies_correct_password(self):
        result = self.use_case.verify_password(
            self.user.id,
            self.password,
        )

        self.assertTrue(result.is_valid)

    def test_returns_user_authentication_data_interface(self):
        result = self.use_case.verify_password(
            self.user.id,
            self.password,
        )

        self.assertIsInstance(result, UserAuthenticationDataInterface)

    def test_returns_correct_user_id(self):
        result = self.use_case.verify_password(
            self.user.id,
            self.password,
        )

        self.assertEqual(result.user_id, self.user.id)

    def test_returns_is_valid_as_boolean(self):
        result = self.use_case.verify_password(
            self.user.id,
            self.password,
        )

        self.assertIsInstance(result.is_valid, bool)

    # --------------------------------------------------
    # Incorrect Password
    # --------------------------------------------------

    def test_returns_false_for_incorrect_password(self):
        result = self.use_case.verify_password(
            self.user.id,
            "WrongPassword@123",
        )

        self.assertFalse(result.is_valid)

    def test_returns_false_when_user_has_no_password(self):
        another_user = self.create_user_use_case.create_user(
            UserDataInterface(
                name="Ahmed",
                email="ahmed@studio.com",
                phone_number="+923012345679",
                role_id=self.role.id,
            )
        )

        result = self.use_case.verify_password(
            another_user.id,
            self.password,
        )

        self.assertFalse(result.is_valid)

    # --------------------------------------------------
    # Invalid Input
    # --------------------------------------------------

    def test_rejects_missing_user_id(self):
        with self.assertRaises(ValidationError):
            self.use_case.verify_password(
                None,
                self.password,
            )

    def test_rejects_zero_user_id(self):
        with self.assertRaises(ValidationError):
            self.use_case.verify_password(
                0,
                self.password,
            )

    def test_rejects_negative_user_id(self):
        with self.assertRaises(ValidationError):
            self.use_case.verify_password(
                -1,
                self.password,
            )

    def test_rejects_missing_password(self):
        with self.assertRaises(ValidationError):
            self.use_case.verify_password(
                self.user.id,
                None,
            )

    def test_rejects_empty_password(self):
        with self.assertRaises(ValidationError):
            self.use_case.verify_password(
                self.user.id,
                "",
            )

    def test_rejects_password_without_uppercase(self):
        with self.assertRaises(ValidationError):
            self.use_case.verify_password(
                self.user.id,
                "password@123",
            )

    def test_rejects_password_without_lowercase(self):
        with self.assertRaises(ValidationError):
            self.use_case.verify_password(
                self.user.id,
                "PASSWORD@123",
            )

    def test_rejects_password_without_digit(self):
        with self.assertRaises(ValidationError):
            self.use_case.verify_password(
                self.user.id,
                "Password@ABC",
            )

    def test_rejects_password_without_special_character(self):
        with self.assertRaises(ValidationError):
            self.use_case.verify_password(
                self.user.id,
                "Password123",
            )

    def test_rejects_password_containing_spaces(self):
        with self.assertRaises(ValidationError):
            self.use_case.verify_password(
                self.user.id,
                "Password @123",
            )

    # --------------------------------------------------
    # Cleanup
    # --------------------------------------------------

    def tearDown(self):
        ConfigurationRepository.reset_memory_repositories()


if __name__ == "__main__":
    unittest.main()
