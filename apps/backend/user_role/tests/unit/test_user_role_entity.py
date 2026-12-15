import unittest

from user_role.domain.entities.user_role import UserRole, UserRoleEntity
from common.exceptions.validation_error import (
    ValidationError,
)
from apps.backend.users.infrastructure.error_list.user_error_list import (
    UserErrorList,
)


class UserRoleEntityTests(unittest.TestCase):

    def _code(self, value):
        with self.assertRaises(ValidationError) as cm:
            UserRoleEntity(code=value, label="Label")

        return cm.exception.code

    def test_code_getter_returns_plain_string(self):
        self.assertEqual(
            UserRoleEntity(code=UserRole.ADMIN, label="A").code,
            "ADMIN",
        )
        self.assertEqual(
            UserRoleEntity(code="INSTRUCTOR", label="I").code,
            "INSTRUCTOR",
        )

    def test_code_required(self):
        self.assertEqual(
            self._code(None),
            UserErrorList.CODE_REQUIRED,
        )

    def test_unrecognized_code_raises_module_error_not_valueerror(self):
        self.assertEqual(
            self._code("SUPERUSER"),
            UserErrorList.CODE_UNRECOGNIZED,
        )

    def test_code_too_long(self):
        with self.assertRaises(ValidationError) as cm:
            UserRoleEntity(
                code="x" * 51,
                label="Label",
            )

        self.assertEqual(
            cm.exception.code,
            UserErrorList.CODE_TOO_LONG,
        )

    def test_code_is_stripped(self):
        entity = UserRoleEntity(
            code="  ADMIN  ",
            label="Label",
        )

        self.assertEqual(entity.code, "ADMIN")

    def test_code_is_case_insensitive(self):
        entity = UserRoleEntity(
            code="admin",
            label="Label",
        )

        self.assertEqual(entity.code, "ADMIN")

    def test_code_is_enum(self):
        entity = UserRoleEntity(
            code="ADMIN",
            label="Label",
        )

        self.assertIsInstance(entity._code, UserRole)

    def test_code_is_enum_with_enum_input(self):
        entity = UserRoleEntity(
            code=UserRole.ADMIN,
            label="Label",
        )

        self.assertIsInstance(entity._code, UserRole)
        self.assertEqual(entity.code, "ADMIN")

    def test_label_required_and_stripped(self):
        for bad in (None, "", "   "):
            with self.assertRaises(ValidationError) as cm:
                UserRoleEntity(
                    code="ADMIN",
                    label=bad,
                )

            self.assertEqual(
                cm.exception.code,
                UserErrorList.LABEL_REQUIRED,
            )

        entity = UserRoleEntity(
            code="ADMIN",
            label="  Administrator ",
        )

        self.assertEqual(
            entity.label,
            "Administrator",
        )

    def test_label_too_long(self):
        with self.assertRaises(ValidationError) as cm:
            UserRoleEntity(
                code="ADMIN",
                label="x" * 101,
            )

        self.assertEqual(
            cm.exception.code,
            UserErrorList.LABEL_TOO_LONG,
        )

    def test_label_is_str(self):
        entity = UserRoleEntity(
            code="ADMIN",
            label="Administrator",
        )

        self.assertIsInstance(
            entity.label,
            str,
        )

    def test_label_is_case_sensitive(self):
        entity = UserRoleEntity(
            code="ADMIN",
            label="Administrator",
        )

        self.assertEqual(
            entity.label,
            "Administrator",
        )

    def test_code_too_long_takes_precedence_over_label_too_long(self):
        with self.assertRaises(ValidationError) as cm:
            UserRoleEntity(
                code="x" * 51,
                label="x" * 101,
            )

        self.assertEqual(
            cm.exception.code,
            UserErrorList.CODE_TOO_LONG,
        )

    def test_unrecognized_code_takes_precedence_over_label_too_long(self):
        with self.assertRaises(ValidationError) as cm:
            UserRoleEntity(
                code="SUPERUSER",
                label="x" * 101,
            )

        self.assertEqual(
            cm.exception.code,
            UserErrorList.CODE_UNRECOGNIZED,
        )


if __name__ == "__main__":
    unittest.main()