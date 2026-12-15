import unittest

from repo_configuration.config import ConfigurationRepository

from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.create_user import CreateUserUseCase
from users.domain.application.usecases.delete_user import DeleteUserUseCase
from users.domain.application.usecases.get_user import GetUserUseCase
from common.exceptions.validation_error import ValidationError
from user_role.domain.entities.user_role import UserRoleEntity


class DeleteUserUseCaseTests(unittest.TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()

        self.repository = ConfigurationRepository.user_repository()
        self.role_repository = ConfigurationRepository.role_repository()
        role = self.role_repository.create(
            UserRoleEntity(id=None, code="LEARNER", label="Learner")
        )
        self.role_id = role.id

        self.created = CreateUserUseCase(
            self.repository,
            self.role_repository,
        ).create_user(
            UserDataInterface(
                name="To Delete",
                email="delete-me@studio.com",
                phone_number="+923001234567",
                role_id=self.role_id,
            )
        )

        self.use_case = DeleteUserUseCase(self.repository)

    # DEACTIVATE BY ID

    def test_deactivates_user_by_id(self):
        result = self.use_case.deactivate_user_by_id(self.created.id)

        self.assertFalse(result.is_active)

    def test_returns_deactivated_user_by_id(self):
        result = self.use_case.deactivate_user_by_id(self.created.id)

        self.assertEqual(result.id, self.created.id)
        self.assertEqual(result.name, "To Delete")
        self.assertEqual(result.email, "delete-me@studio.com")
        self.assertEqual(result.phone_number, "+923001234567")
        self.assertEqual(result.role_id, self.role_id)
        self.assertFalse(result.is_active)

    def test_deactivation_by_id_does_not_remove_user(self):
        self.use_case.deactivate_user_by_id(self.created.id)

        user = GetUserUseCase(self.repository).get_user(self.created.id)

        self.assertIsNotNone(user)
        self.assertEqual(user.id, self.created.id)
        self.assertFalse(user.is_active)

    def test_deactivation_by_id_does_not_affect_other_users(self):
        other_user = CreateUserUseCase(
            self.repository,
            self.role_repository,
        ).create_user(
            UserDataInterface(
                name="Other User",
                email="other@studio.com",
                phone_number="+923001234568",
                role_id=self.role_id,
            )
        )

        self.use_case.deactivate_user_by_id(self.created.id)

        user = GetUserUseCase(self.repository).get_user(other_user.id)

        self.assertTrue(user.is_active)
        self.assertEqual(user.name, "Other User")

    def test_raises_for_missing_user_during_deactivation(self):
        with self.assertRaises(ValidationError):
            self.use_case.deactivate_user_by_id(99999)

    def test_raises_for_none_id_during_deactivation(self):
        with self.assertRaises(ValidationError):
            self.use_case.deactivate_user_by_id(None)

    def test_raises_for_zero_id_during_deactivation(self):
        with self.assertRaises(ValidationError):
            self.use_case.deactivate_user_by_id(0)

    def test_raises_for_negative_id_during_deactivation(self):
        with self.assertRaises(ValidationError):
            self.use_case.deactivate_user_by_id(-1)

    def test_raises_for_non_integer_id_during_deactivation(self):
        with self.assertRaises(ValidationError):
            self.use_case.deactivate_user_by_id("not-an-id")

    def test_raises_when_deactivating_already_inactive_user(self):
        self.use_case.deactivate_user_by_id(self.created.id)

        with self.assertRaises(ValidationError):
            self.use_case.deactivate_user_by_id(self.created.id)

    # DEACTIVATE BY EMAIL

    def test_deactivates_user_by_email(self):
        result = self.use_case.deactivate_user_by_email(
            self.created.email
        )

        self.assertFalse(result.is_active)

    def test_returns_deactivated_user_by_email(self):
        result = self.use_case.deactivate_user_by_email(
            self.created.email
        )

        self.assertEqual(result.id, self.created.id)
        self.assertEqual(result.name, "To Delete")
        self.assertEqual(result.email, "delete-me@studio.com")
        self.assertEqual(result.phone_number, "+923001234567")
        self.assertEqual(result.role_id, self.role_id)
        self.assertFalse(result.is_active)

    def test_deactivation_by_email_does_not_remove_user(self):
        self.use_case.deactivate_user_by_email(self.created.email)

        user = GetUserUseCase(self.repository).get_user(self.created.id)

        self.assertIsNotNone(user)
        self.assertEqual(user.id, self.created.id)
        self.assertFalse(user.is_active)

    def test_raises_for_missing_email_during_deactivation(self):
        with self.assertRaises(ValidationError):
            self.use_case.deactivate_user_by_email(None)

    def test_raises_for_nonexistent_email_during_deactivation(self):
        with self.assertRaises(ValidationError):
            self.use_case.deactivate_user_by_email(
                "nonexistent@studio.com"
            )

    def test_raises_when_deactivating_already_inactive_user_by_email(self):
        self.use_case.deactivate_user_by_id(self.created.id)

        with self.assertRaises(ValidationError):
            self.use_case.deactivate_user_by_email(
                self.created.email
            )

    # DELETE BY ID

    def test_deletes_user_by_id(self):
        self.use_case.delete_user_by_id(self.created.id)

        self.assertIsNone(self.repository.get_by_id(self.created.id))

    def test_returns_deleted_user_by_id(self):
        result = self.use_case.delete_user_by_id(self.created.id)

        self.assertEqual(result.id, self.created.id)
        self.assertEqual(result.name, "To Delete")
        self.assertEqual(result.email, "delete-me@studio.com")
        self.assertEqual(result.phone_number, "+923001234567")
        self.assertEqual(result.role_id, self.role_id)
        self.assertIsNone(self.repository.get_by_id(self.created.id))

    def test_delete_by_id_does_not_remove_user(self):
        self.use_case.deactivate_user_by_id(self.created.id)

        user = GetUserUseCase(self.repository).get_user(self.created.id)

        self.assertIsNotNone(user)
        self.assertEqual(user.id, self.created.id)
        self.assertFalse(user.is_active)

    def test_delete_by_id_does_not_affect_other_users(self):
        other_user = CreateUserUseCase(
            self.repository,
            self.role_repository,
        ).create_user(
            UserDataInterface(
                name="Other User",
                email="other@studio.com",
                phone_number="+923001234568",
                role_id=self.role_id,
            )
        )

        self.use_case.delete_user_by_id(self.created.id)

        user = GetUserUseCase(self.repository).get_user(other_user.id)

        self.assertTrue(user.is_active)
        self.assertEqual(user.name, "Other User")

    def test_raises_for_missing_user_during_deletion_by_id(self):
        with self.assertRaises(ValidationError):
            self.use_case.delete_user_by_id(99999)

    def test_raises_for_none_id_during_deletion(self):
        with self.assertRaises(ValidationError):
            self.use_case.delete_user_by_id(None)

    def test_raises_for_zero_id_during_deletion(self):
        with self.assertRaises(ValidationError):
            self.use_case.delete_user_by_id(0)

    def test_raises_for_negative_id_during_deletion(self):
        with self.assertRaises(ValidationError):
            self.use_case.delete_user_by_id(-1)

    def test_raises_for_non_integer_id_during_deletion(self):
        with self.assertRaises(ValidationError):
            self.use_case.delete_user_by_id("not-an-id")

    def test_deletes_already_inactive_user_by_id(self):
        self.use_case.deactivate_user_by_id(self.created.id)

        result = self.use_case.delete_user_by_id(self.created.id)

        self.assertEqual(result.id, self.created.id)
        self.assertFalse(result.is_active)

    # DELETE BY EMAIL

    def test_deletes_user_by_email(self):
        self.use_case.delete_user_by_email(self.created.email)

        self.assertIsNone(self.repository.get_by_id(self.created.id))

    def test_returns_deleted_user_by_email(self):
        result = self.use_case.delete_user_by_email(self.created.email)

        self.assertEqual(result.id, self.created.id)
        self.assertEqual(result.name, "To Delete")
        self.assertEqual(result.email, "delete-me@studio.com")
        self.assertEqual(result.phone_number, "+923001234567")
        self.assertEqual(result.role_id, self.role_id)
        self.assertIsNone(self.repository.get_by_id(self.created.id))

    def test_delete_by_email_does_not_remove_user(self):
        self.use_case.deactivate_user_by_email(self.created.email)

        user = GetUserUseCase(self.repository).get_user(self.created.id)

        self.assertIsNotNone(user)
        self.assertEqual(user.id, self.created.id)
        self.assertFalse(user.is_active)

    def test_raises_for_missing_email_during_deletion(self):
        with self.assertRaises(ValidationError):
            self.use_case.delete_user_by_email(None)

    def test_raises_for_nonexistent_email_during_deletion(self):
        with self.assertRaises(ValidationError):
            self.use_case.delete_user_by_email(
                "nonexistent@studio.com"
            )

    def test_deletes_already_inactive_user_by_email(self):
        self.use_case.deactivate_user_by_id(self.created.id)

        result = self.use_case.delete_user_by_email(
            self.created.email
        )

        self.assertEqual(result.id, self.created.id)
        self.assertFalse(result.is_active)


if __name__ == "__main__":
    unittest.main()