import unittest

from repo_configuration.config import ConfigurationRepository

from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.create_user import CreateUserUseCase
from common.exceptions.validation_error import ValidationError


class CreateUserUseCaseTests(unittest.TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()

        self.user_repository = ConfigurationRepository.user_repository()
        self.user_role_repository = ConfigurationRepository.role_repository()

        self.use_case = CreateUserUseCase(
            self.user_repository,
            self.user_role_repository,
        )

    def test_creates_user_with_assigned_id(self):
        user = self.use_case.create_user(
            UserDataInterface(
                name="Fatima Rahman",
                email="fatima@studio.com",
                phone="+923012345678",
                role_id=1,
            )
        )

        self.assertIsNotNone(user.id)
        self.assertEqual(user.name, "Fatima Rahman")
        self.assertEqual(user.email, "fatima@studio.com")
        self.assertEqual(user.phone, "+923012345678")
        self.assertEqual(user.role_id, 1)
        self.assertTrue(user.is_active)

    def test_strips_whitespace_from_name(self):
        user = self.use_case.create_user(
            UserDataInterface(
                name="  Fatima Rahman  ",
                email="fatima@studio.com",
                phone="+923001235055",
                role_id=1,
            )
        )

        self.assertEqual(user.name, "Fatima Rahman")

    def test_normalizes_email_to_lowercase(self):
        user = self.use_case.create_user(
            UserDataInterface(
                name="Ahmed",
                email="AHMED@Studio.com",
                phone="+923001235054",
                role_id=2,
            )
        )

        self.assertEqual(user.email, "ahmed@studio.com")

    def test_rejects_duplicate_email(self):
        self.use_case.create_user(
            UserDataInterface(
                name="First",
                email="dup@studio.com",
                phone="+923001235053",
                role_id=3,
            )
        )

        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="Second",
                    email="dup@studio.com",
                    phone="+923001235052",
                    role_id=3,
                )
            )

    def test_rejects_empty_name(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="   ",
                    email="nathani@studio.com",
                    phone="+923001235051",
                    role_id=3,
                )
            )

    def test_accepts_name_at_maximum_length(self):
        name = "A" * 50

        user = self.use_case.create_user(
            UserDataInterface(
                name=name,
                email="maxname@studio.com",
                phone="+923001235050",
                role_id=3,
            )
        )

        self.assertEqual(user.name, name)

    def test_rejects_name_over_maximum_length(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="A" * 51,
                    email="longname@studio.com",
                    phone="+923001235049",
                    role_id=3,
                )
            )

    def test_rejects_invalid_email(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="Fatima Rahman",
                    email="fatima_studio.com",
                    phone="+923001235048",
                    role_id=3,
                )
            )

    def test_rejects_empty_email(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="Fatima Rahman",
                    email="   ",
                    phone="+923001235047",
                    role_id=3,
                )
            )

    def test_rejects_invalid_email_without_domain(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="Fatima",
                    email="fatima@",
                    phone="+923001235046",
                    role_id=3,
                )
            )

    def test_rejects_invalid_email_without_local_part(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="Fatima",
                    email="@studio.com",
                    phone="+923001235045",
                    role_id=3,
                )
            )

    def test_rejects_invalid_email_without_dot_in_domain(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="Fatima",
                    email="fatima@studio",
                    phone="+923001235044",
                    role_id=3,
                )
            )

    def test_rejects_email_with_multiple_at_symbols(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="Fatima",
                    email="fatima@@studio.com",
                    phone="+923001235043",
                    role_id=3,
                )
            )

    def test_rejects_email_with_spaces(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="Fatima",
                    email="fatima studio@studio.com",
                    phone="+923001235042",
                    role_id=3,
                )
            )

    def test_duplicate_email_is_case_insensitive(self):
        self.use_case.create_user(
            UserDataInterface(
                name="First",
                email="Ahmed@Studio.com",
                phone="+923001235038",
                role_id=3,
            )
        )

        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="Second",
                    email="ahmed@studio.com",
                    phone="+923001235037",
                    role_id=3,
                )
            )

    def test_rejects_invalid_role(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="Mohammed",
                    email="mohammed@studio.com",
                    phone="+923001235031",
                    role_id=99,
                )
            )

    def test_rejects_empty_role(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="Farhan",
                    email="Farhan@studio.com",
                    phone="+923001235030",
                    role_id=None,
                )
            )

    def test_rejects_none_role(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="Fatima",
                    email="Fatima@studio.com",
                    phone="+923001235029",
                    role_id=None,
                )
            )

    def test_rejects_none_name(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name=None,
                    email="Fatima@studio.com",
                    phone="+923001235028",
                    role_id=3,
                )
            )

    # ADDITIONAL TEST CASES

    def test_accepts_role_id_for_learner(self):
        user = self.use_case.create_user(
            UserDataInterface(
                name="Ahmed",
                email="ahmed@studio.com",
                phone="+923001235027",
                role_id=3,
            )
        )

        self.assertEqual(user.role_id, 3)

    def test_rejects_none_email(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="Fatima",
                    email=None,
                    phone="+923001235026",
                    role_id=3,
                )
            )

    def test_rejects_email_over_maximum_length(self):
        email = "a" * 30 + "@studio.com"

        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="Fatima",
                    email=email,
                    phone="+923001235025",
                    role_id=3,
                )
            )

    def test_rejects_email_with_numeric_only_domain(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="Fatima",
                    email="user@12342.com",
                    phone="+923001235024",
                    role_id=3,
                )
            )

    def test_rejects_email_with_consecutive_at_symbols(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="Fatima",
                    email="user@@example.com",
                    phone="+923001235023",
                    role_id=3,
                )
            )

    def test_rejects_email_without_valid_tld(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="Fatima",
                    email="user@example.c",
                    phone="+923001235022",
                    role_id=3,
                )
            )

    def test_rejects_email_with_special_character_in_domain(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="Fatima",
                    email="user@exa_mple.com",
                    phone="+923001235021",
                    role_id=3,
                )
            )

    def test_rejects_email_with_leading_dot_in_local_part(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="Fatima",
                    email=".user@example.com",
                    phone="+923001235020",
                    role_id=3,
                )
            )

    def test_rejects_email_with_trailing_dot_in_local_part(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="Fatima",
                    email="user.@example.com",
                    phone="+923001235019",
                    role_id=3,
                )
            )

    def test_rejects_email_with_consecutive_dots(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="Fatima",
                    email="user..name@example.com",
                    phone="+923001235018",
                    role_id=3,
                )
            )

    def test_rejects_name_with_none_value(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name=None,
                    email="noname@studio.com",
                    phone="+923001235010",
                    role_id=3,
                )
            )

    def test_rejects_name_with_only_whitespace(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="\t\n   ",
                    email="whitespace@studio.com",
                    phone="+923001235009",
                    role_id=3,
                )
            )

    def test_failed_creation_does_not_prevent_valid_creation_with_same_email(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="",
                    email="retry@studio.com",
                    phone="+923001235008",
                    role_id=3,
                )
            )

        user = self.use_case.create_user(
            UserDataInterface(
                name="Valid User",
                email="retry@studio.com",
                phone="+923001235007",
                role_id=3,
            )
        )

        self.assertIsNotNone(user.id)
        self.assertEqual(user.email, "retry@studio.com")

    def test_creates_multiple_users_with_different_emails(self):
        first_user = self.use_case.create_user(
            UserDataInterface(
                name="First User",
                email="first@studio.com",
                phone="+923001235006",
                role_id=3,
            )
        )

        second_user = self.use_case.create_user(
            UserDataInterface(
                name="Second User",
                email="second@studio.com",
                phone="+923001235005",
                role_id=3,
            )
        )

        self.assertIsNotNone(first_user.id)
        self.assertIsNotNone(second_user.id)
        self.assertNotEqual(first_user.id, second_user.id)
        self.assertNotEqual(first_user.email, second_user.email)

    def test_created_user_is_active_by_default(self):
        user = self.use_case.create_user(
            UserDataInterface(
                name="Active User",
                email="active@studio.com",
                phone="+923001235004",
                role_id=3,
            )
        )

        self.assertTrue(user.is_active)

    def test_created_user_has_correct_role(self):
        user = self.use_case.create_user(
            UserDataInterface(
                name="Admin User",
                email="admin@studio.com",
                phone="+923001235003",
                role_id=1,
            )
        )

        self.assertEqual(user.role_id, 1)

    def test_created_user_has_correct_name(self):
        user = self.use_case.create_user(
            UserDataInterface(
                name="John Doe",
                email="john@studio.com",
                phone="+923001235002",
                role_id=3,
            )
        )

        self.assertEqual(user.name, "John Doe")

    def test_created_user_has_normalized_email(self):
        user = self.use_case.create_user(
            UserDataInterface(
                name="John Doe",
                email="JOHN@STUDIO.COM",
                phone="+923001235001",
                role_id=3,
            )
        )

        self.assertEqual(user.email, "john@studio.com")

    def test_rejects_none_phone(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="Fatima",
                    email="fatima@studio.com",
                    phone=None,
                    role_id=3,
                )
            )

    def test_rejects_empty_phone(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="Fatima",
                    email="fatima@studio.com",
                    phone="",
                    role_id=3,
                )
            )

    def test_rejects_invalid_phone(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_user(
                UserDataInterface(
                    name="Fatima",
                    email="fatima@studio.com",
                    phone="123ABC",
                    role_id=3,
                )
            )

    def test_normalizes_phone(self):
        user = self.use_case.create_user(
            UserDataInterface(
                name="Fatima",
                email="fatima@studio.com",
                phone="+923876543210",
                role_id=3,
            )
        )

        self.assertEqual(user.phone, "+923876543210")


if __name__ == "__main__":
    unittest.main()