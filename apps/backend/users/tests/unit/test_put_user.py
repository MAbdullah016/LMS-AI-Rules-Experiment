
import unittest

from repo_configuration.config import ConfigurationRepository

from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.create_user import CreateUserUseCase
from users.domain.application.usecases.put_user import PutUserUseCase
from common.exceptions.validation_error import ValidationError
from user_role.domain.entities.user_role import UserRoleEntity


def _full_update(user, **overrides):
    """Build a complete UserDataInterface representation from an
    existing user, overriding only the fields required by the test.
    PutUserUseCase requires the complete user representation.
    """
    fields = {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "phone_number": user.phone_number,
        "role_id": user.role_id,
        "is_active": user.is_active,
    }

    fields.update(overrides)

    return UserDataInterface(**fields)


class PutUserUseCaseTests(unittest.TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()

        self.repository = ConfigurationRepository.user_repository()
        self.role_repository = ConfigurationRepository.role_repository()

        self.role_ids = {}
        for code, label in (
            ("LEARNER", "Learner"),
            ("INSTRUCTOR", "Instructor"),
        ):
            role = self.role_repository.create(
                UserRoleEntity(id=None, code=code, label=label)
            )
            self.role_ids[code] = role.id

        create = CreateUserUseCase(
            self.repository,
            self.role_repository,
        )

        self.user_a = create.create_user(
            UserDataInterface(
                name="User A",
                email="a@studio.com",
                phone_number="+923001234567",
                role_id=self.role_ids["LEARNER"],
            )
        )

        self.user_b = create.create_user(
            UserDataInterface(
                name="User B",
                email="b@studio.com",
                phone_number="+923001234568",
                role_id=self.role_ids["LEARNER"],
            )
        )

        self.use_case = PutUserUseCase(
            self.repository,
            self.role_repository,
        )

    def test_updates_name(self):
        updated, existing = self.use_case.put_user(
            _full_update(
                self.user_a,
                name="User A Renamed",
            )
        )

        self.assertEqual(
            updated.name,
            "User A Renamed",
        )

    def test_persists_updated_user(self):
        self.use_case.put_user(
            _full_update(
                self.user_a,
                name="Persisted Name",
            )
        )

        stored = self.repository.get_by_id(
            self.user_a.id,
        )

        self.assertEqual(
            stored.name,
            "Persisted Name",
        )

    def test_updates_role(self):
        updated, existing = self.use_case.put_user(
            _full_update(
                self.user_a,
                role_id=self.role_ids["INSTRUCTOR"],
            )
        )

        self.assertEqual(
            updated.role_id,
            self.role_ids["INSTRUCTOR"],
        )

    def test_updates_email(self):
        updated, existing = self.use_case.put_user(
            _full_update(
                self.user_a,
                email="newa@studio.com",
            )
        )

        self.assertEqual(
            updated.email,
            "newa@studio.com",
        )

    def test_updates_phone_number(self):
        updated, existing = self.use_case.put_user(
            _full_update(
                self.user_a,
                phone_number="+923111234567",
            )
        )

        self.assertEqual(
            updated.phone_number,
            "+923111234567",
        )

    def test_persists_updated_phone_number(self):
        self.use_case.put_user(
            _full_update(
                self.user_a,
                phone_number="+923111234567",
            )
        )

        stored = self.repository.get_by_id(
            self.user_a.id,
        )

        self.assertEqual(
            stored.phone_number,
            "+923111234567",
        )

    def test_requires_name_email_and_role(self):
        with self.assertRaises(ValidationError):
            self.use_case.put_user(
                UserDataInterface(
                    id=self.user_a.id,
                    email="a@studio.com",
                    phone_number="+923001234567",
                    role_id=self.role_ids["LEARNER"],
                )
            )

    def test_normalizes_email_to_lowercase(self):
        updated, existing = self.use_case.put_user(
            _full_update(
                self.user_a,
                email="A@STUDIO.COM",
            )
        )

        self.assertEqual(
            updated.email,
            "a@studio.com",
        )

    def test_rejects_invalid_role(self):
        with self.assertRaises(ValidationError):
            self.use_case.put_user(
                _full_update(
                    self.user_a,
                    role_id=999999,
                )
            )

    def test_rejects_non_integer_id(self):
        with self.assertRaises(ValidationError):
            self.use_case.put_user(
                UserDataInterface(
                    id="abc",
                    name="User A",
                    email="a@studio.com",
                    phone_number="+923001234567",
                    role_id=self.role_ids["LEARNER"],
                )
            )

    def test_updates_is_active_to_false(self):
        updated, existing = self.use_case.put_user(
            _full_update(
                self.user_a,
                is_active=False,
            )
        )

        self.assertFalse(
            updated.is_active,
        )

    def test_no_op_when_nothing_actually_changed(self):
        updated, existing = self.use_case.put_user(
            _full_update(self.user_a)
        )

        self.assertEqual(
            updated.name,
            self.user_a.name,
        )

        self.assertEqual(
            updated.email,
            self.user_a.email,
        )

        self.assertEqual(
            updated.phone_number,
            self.user_a.phone_number,
        )

        self.assertEqual(
            updated.role_id,
            self.user_a.role_id,
        )

        self.assertEqual(
            updated.is_active,
            self.user_a.is_active,
        )

    def test_rejects_email_taken_by_another_user(self):
        with self.assertRaises(ValidationError):
            self.use_case.put_user(
                _full_update(
                    self.user_a,
                    email="b@studio.com",
                )
            )

    def test_allows_updating_to_own_current_email(self):
        updated, existing = self.use_case.put_user(
            _full_update(
                self.user_a,
                name="Still User A",
                email="a@studio.com",
            )
        )

        self.assertEqual(
            updated.email,
            "a@studio.com",
        )

    def test_rejects_empty_name(self):
        with self.assertRaises(ValidationError):
            self.use_case.put_user(
                _full_update(
                    self.user_a,
                    name="   ",
                )
            )

    def test_requires_email_and_role_even_when_only_name_changes(self):
        with self.assertRaises(ValidationError):
            self.use_case.put_user(
                UserDataInterface(
                    id=self.user_a.id,
                    name="User A Renamed",
                    phone_number="+923001234567",
                )
            )

    def test_raises_for_missing_user(self):
        with self.assertRaises(ValidationError):
            self.use_case.put_user(
                UserDataInterface(
                    id=99999,
                    name="Ghost",
                    email="ghost@studio.com",
                    phone_number="+923001234569",
                    role_id=self.role_ids["LEARNER"],
                )
            )

    def test_omitting_is_active_defaults_to_active(self):
        deactivated, existing = self.use_case.put_user(
            _full_update(
                self.user_a,
                is_active=False,
            )
        )

        self.assertFalse(
            deactivated.is_active,
        )

        reactivated, existing = self.use_case.put_user(
            UserDataInterface(
                id=self.user_a.id,
                name=self.user_a.name,
                email=self.user_a.email,
                phone_number=self.user_a.phone_number,
                role_id=self.user_a.role_id,
            )
        )

        self.assertTrue(
            reactivated.is_active,
        )

    # Additional tests

    def test_returns_updated_user_and_existing_user(self):
        updated, existing = self.use_case.put_user(
            _full_update(
                self.user_a,
                name="Updated User",
            )
        )

        self.assertEqual(
            updated.name,
            "Updated User",
        )

        self.assertEqual(
            existing.id,
            self.user_a.id,
        )

    def test_returns_existing_user_before_update(self):
        updated, existing = self.use_case.put_user(
            _full_update(
                self.user_a,
                name="Updated User",
            )
        )

        self.assertEqual(
            existing.name,
            "User A",
        )

    def test_updates_multiple_fields(self):
        updated, existing = self.use_case.put_user(
            _full_update(
                self.user_a,
                name="Updated User",
                email="updated@studio.com",
                phone_number="+923111234567",
                role_id=self.role_ids["INSTRUCTOR"],
                is_active=False,
            )
        )

        self.assertEqual(
            updated.name,
            "Updated User",
        )

        self.assertEqual(
            updated.email,
            "updated@studio.com",
        )

        self.assertEqual(
            updated.phone_number,
            "+923111234567",
        )

        self.assertEqual(
            updated.role_id,
            self.role_ids["INSTRUCTOR"],
        )

        self.assertFalse(
            updated.is_active,
        )

    def test_rejects_invalid_email_format(self):
        with self.assertRaises(ValidationError):
            self.use_case.put_user(
                _full_update(
                    self.user_a,
                    email="invalid-email",
                )
            )

    def test_rejects_missing_id(self):
        with self.assertRaises(ValidationError):
            self.use_case.put_user(
                UserDataInterface(
                    name="User A",
                    email="a@studio.com",
                    phone_number="+923001234567",
                    role_id=self.role_ids["LEARNER"],
                )
            )

    def test_does_not_modify_other_user(self):
        self.use_case.put_user(
            _full_update(
                self.user_a,
                name="Updated User A",
            )
        )

        stored_user_b = self.repository.get_by_id(
            self.user_b.id,
        )

        self.assertEqual(
            stored_user_b.name,
            "User B",
        )

        self.assertEqual(
            stored_user_b.email,
            "b@studio.com",
        )

        self.assertEqual(
            stored_user_b.phone_number,
            "+923001234568",
        )

    def test_updated_user_has_same_id(self):
        updated, existing = self.use_case.put_user(
            _full_update(
                self.user_a,
                name="Updated User",
            )
        )

        self.assertEqual(
            updated.id,
            self.user_a.id,
        )

    def test_rejects_name_exceeding_max_length(self):
        with self.assertRaises(ValidationError):
            self.use_case.put_user(
                _full_update(
                    self.user_a,
                    name="A" * 51,
                )
            )


if __name__ == "__main__":
    unittest.main()
