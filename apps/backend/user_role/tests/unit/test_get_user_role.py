import unittest

from repo_configuration.config import ConfigurationRepository

from user_role.domain.application.usecases.get_user_role import (
    GetUserRoleUseCase,
)
from common.exceptions.validation_error import (
    ValidationError,
)


class GetUserRoleUseCaseTests(unittest.TestCase):
    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()
        self.repository = ConfigurationRepository.role_repository()
        self.use_case = GetUserRoleUseCase(self.repository)

    def test_returns_known_role(self):
        role = self.use_case.execute("ADMIN")

        self.assertEqual(role.code, "ADMIN")
        self.assertEqual(role.label, "Administrator")

    def test_raises_for_unknown_role(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute("SUPERUSER")

    def test_raises_for_empty_role(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute("")

    def test_raises_for_none_role(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute(None)

    def test_raises_for_whitespace_role(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute("   ")

    def test_raises_for_numeric_role(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute(123)

    def test_raises_for_special_character_role(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute("@dmin")

    def test_raises_for_long_role(self):
        long_role = "A" * 51

        with self.assertRaises(ValidationError):
            self.use_case.execute(long_role)

    def test_raises_for_role_with_spaces(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute("ADMIN ROLE")

    def test_raises_for_role_with_newline(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute("ADMIN\n")

    def test_raises_for_role_with_tab(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute("ADMIN\t")

    def test_raises_for_role_with_unicode(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute("ADMIN\u2603")

    def test_raises_for_role_with_non_string_type(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute(["ADMIN"])

    def test_raises_for_role_with_dict_type(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute({"role": "ADMIN"})

    def test_raises_for_role_with_boolean_type(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute(True)

    def test_raises_for_role_with_float_type(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute(1.23)

    def test_raises_for_role_with_complex_type(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute(complex(1, 2))

    def test_raises_for_role_with_set_type(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute({"ADMIN", "USER"})

    def test_raises_for_role_with_tuple_type(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute(("ADMIN", "USER"))

    def test_raises_for_role_with_bytes_type(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute(b"ADMIN")

    def test_raises_for_role_with_bytearray_type(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute(bytearray(b"ADMIN"))

    def test_raises_for_role_with_memoryview_type(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute(memoryview(b"ADMIN"))

    def test_raises_for_role_with_frozenset_type(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute(frozenset(["ADMIN"]))

    def test_raises_for_none_type(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute(None)

    def test_raises_for_empty_string(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute("")

    def test_raises_for_whitespace_string(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute("   ")

    def test_raises_for_special_characters(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute("ADMIN$")

    def test_raises_for_leading_whitespace(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute(" ADMIN")

    def test_raises_for_trailing_whitespace(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute("ADMIN ")

    def test_raises_for_internal_whitespace(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute("AD MIN")

    def test_raises_for_newline_character(self):
        with self.assertRaises(ValidationError):
            self.use_case.execute("ADMIN\n")


if __name__ == "__main__":
    unittest.main()