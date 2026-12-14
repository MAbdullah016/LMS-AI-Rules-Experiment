
import unittest
from datetime import datetime

from users.domain.entities.user import UserEntity
from common.exceptions.validation_error import ValidationError


class UserEntityTests(unittest.TestCase):

    def create_entity(self, **kwargs):
        data = {
            "id": None,
            "name": "Ahmed",
            "email": "ahmed@studio.com",
            "phone_number": "+923001234567",
            "role_id": 1,
        }

        data.update(kwargs)

        return UserEntity(**data)

    # ------------------------------------------------------------------
    # ID
    # ------------------------------------------------------------------

    def test_accepts_none_id(self):
        entity = self.create_entity(id=None)

        self.assertIsNone(entity.id)

    def test_accepts_integer_id(self):
        entity = self.create_entity(id=10)

        self.assertEqual(entity.id, 10)

    def test_rejects_non_integer_id(self):
        with self.assertRaises(ValidationError):
            self.create_entity(id="10")

    def test_rejects_boolean_id(self):
        with self.assertRaises(ValidationError):
            self.create_entity(id=True)

    # ------------------------------------------------------------------
    # Name
    # ------------------------------------------------------------------

    def test_accepts_normal_name(self):
        entity = self.create_entity(name="Ahmed Khan")

        self.assertEqual(entity.name, "Ahmed Khan")

    def test_trims_name(self):
        entity = self.create_entity(name="  Ahmed Khan  ")

        self.assertEqual(entity.name, "Ahmed Khan")

    def test_rejects_empty_name(self):
        with self.assertRaises(ValidationError):
            self.create_entity(name="")

    def test_rejects_whitespace_only_name(self):
        with self.assertRaises(ValidationError):
            self.create_entity(name="   ")

    def test_rejects_none_name(self):
        with self.assertRaises(ValidationError):
            self.create_entity(name=None)

    def test_rejects_non_string_name(self):
        with self.assertRaises(ValidationError):
            self.create_entity(name=123)

    def test_accepts_name_at_max_length(self):
        entity = self.create_entity(
            name="x" * UserEntity.MAX_NAME_LENGTH
        )

        self.assertEqual(
            len(entity.name),
            UserEntity.MAX_NAME_LENGTH,
        )

    def test_rejects_name_over_max_length(self):
        with self.assertRaises(ValidationError):
            self.create_entity(
                name="x" * (UserEntity.MAX_NAME_LENGTH + 1)
            )

    def test_name_setter_updates_name(self):
        entity = self.create_entity()
        entity.name = "Ahmed Khan"

        self.assertEqual(entity.name, "Ahmed Khan")

    # ------------------------------------------------------------------
    # Email
    # ------------------------------------------------------------------

    def test_accepts_valid_email(self):
        entity = self.create_entity(email="ahmed@studio.com")

        self.assertEqual(entity.email, "ahmed@studio.com")

    def test_normalizes_email_to_lowercase(self):
        entity = self.create_entity(email="AHMED@STUDIO.COM")

        self.assertEqual(entity.email, "ahmed@studio.com")

    def test_trims_email(self):
        entity = self.create_entity(email="  ahmed@studio.com  ")

        self.assertEqual(entity.email, "ahmed@studio.com")

    def test_accepts_email_at_max_length(self):
        email = "a" * 29 + "@studio.com"

        entity = self.create_entity(email=email)

        self.assertEqual(
            len(entity.email),
            UserEntity.MAX_EMAIL_LENGTH,
        )

    def test_rejects_email_over_max_length(self):
        email = "a" * 30 + "@studio.com"

        with self.assertRaises(ValidationError):
            self.create_entity(email=email)

    def test_rejects_empty_email(self):
        with self.assertRaises(ValidationError):
            self.create_entity(email="")

    def test_rejects_whitespace_only_email(self):
        with self.assertRaises(ValidationError):
            self.create_entity(email="   ")

    def test_rejects_none_email(self):
        with self.assertRaises(ValidationError):
            self.create_entity(email=None)

    def test_rejects_non_string_email(self):
        with self.assertRaises(ValidationError):
            self.create_entity(email=123)

    def test_rejects_email_without_at_symbol(self):
        with self.assertRaises(ValidationError):
            self.create_entity(email="ahmedstudio.com")

    def test_rejects_email_with_multiple_at_symbols(self):
        with self.assertRaises(ValidationError):
            self.create_entity(email="ahmed@@studio.com")

    def test_rejects_email_without_local_part(self):
        with self.assertRaises(ValidationError):
            self.create_entity(email="@studio.com")

    def test_rejects_email_without_domain(self):
        with self.assertRaises(ValidationError):
            self.create_entity(email="ahmed@")

    def test_rejects_email_without_domain_extension(self):
        with self.assertRaises(ValidationError):
            self.create_entity(email="ahmed@studio")

    def test_rejects_email_with_invalid_domain(self):
        with self.assertRaises(ValidationError):
            self.create_entity(email="ahmed@-studio.com")

    def test_rejects_email_with_invalid_top_level_domain(self):
        with self.assertRaises(ValidationError):
            self.create_entity(email="ahmed@studio.c1")

    def test_rejects_email_with_consecutive_dots_in_local_part(self):
        with self.assertRaises(ValidationError):
            self.create_entity(email="ahmed..khan@studio.com")

    def test_rejects_email_with_consecutive_dots_in_domain(self):
        with self.assertRaises(ValidationError):
            self.create_entity(email="ahmed@studio..com")

    # ------------------------------------------------------------------
    # Role ID
    # ------------------------------------------------------------------

    def test_accepts_valid_role_id(self):
        entity = self.create_entity(role_id=1)

        self.assertEqual(entity.role_id, 1)

    def test_accepts_different_role_id(self):
        entity = self.create_entity(role_id=10)

        self.assertEqual(entity.role_id, 10)

    def test_rejects_none_role_id(self):
        with self.assertRaises(ValidationError):
            self.create_entity(role_id=None)

    def test_rejects_zero_role_id(self):
        with self.assertRaises(ValidationError):
            self.create_entity(role_id=0)

    def test_rejects_negative_role_id(self):
        with self.assertRaises(ValidationError):
            self.create_entity(role_id=-1)

    def test_rejects_non_integer_role_id(self):
        with self.assertRaises(ValidationError):
            self.create_entity(role_id="1")

    def test_rejects_boolean_role_id(self):
        with self.assertRaises(ValidationError):
            self.create_entity(role_id=True)

    # ------------------------------------------------------------------
    # Is Active
    # ------------------------------------------------------------------

    def test_is_active_defaults_to_true(self):
        entity = self.create_entity()

        self.assertTrue(entity.is_active)

    def test_accepts_active_user(self):
        entity = self.create_entity(is_active=True)

        self.assertTrue(entity.is_active)

    def test_accepts_inactive_user(self):
        entity = self.create_entity(is_active=False)

        self.assertFalse(entity.is_active)

    def test_none_is_active_defaults_to_true(self):
        entity = self.create_entity(is_active=None)

        self.assertTrue(entity.is_active)

    def test_converts_is_active_to_boolean(self):
        entity = self.create_entity(is_active=0)

        self.assertFalse(entity.is_active)

    # ------------------------------------------------------------------
    # Last Login
    # ------------------------------------------------------------------

    def test_last_login_defaults_to_none(self):
        entity = self.create_entity()

        self.assertIsNone(entity.last_login)

    def test_accepts_last_login_datetime(self):
        value = datetime(2026, 11, 21, 12, 30)

        entity = self.create_entity(last_login=value)

        self.assertEqual(entity.last_login, value)

    def test_accepts_none_last_login(self):
        entity = self.create_entity(last_login=None)

        self.assertIsNone(entity.last_login)

    def test_last_login_setter_updates_value(self):
        entity = self.create_entity()
        value = datetime(2026, 11, 21, 12, 30)

        entity.last_login = value

        self.assertEqual(entity.last_login, value)


if __name__ == "__main__":
    unittest.main()
