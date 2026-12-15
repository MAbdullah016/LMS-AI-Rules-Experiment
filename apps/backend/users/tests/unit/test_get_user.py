
import unittest
from unittest.mock import patch, sentinel

from repo_configuration.config import ConfigurationRepository

from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.create_user import CreateUserUseCase
from users.domain.application.usecases.get_user import GetUserUseCase
from common.exceptions.validation_error import ValidationError
from common.pagination.pagination import PaginatedQuery
from users.domain.application.usecases.boundaries.user_boundaries import UserBoundaries
from user_role.domain.entities.user_role import UserRoleEntity


class GetUserUseCaseTests(unittest.TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()

        self.repository = ConfigurationRepository.user_repository()
        self.role_repository = ConfigurationRepository.role_repository()
        self.role_ids = self.create_roles()

        self.created = CreateUserUseCase(
            self.repository,
            self.role_repository,
        ).create_user(
            UserDataInterface(
                name="Ahmed Khan",
                email="ahmed@studio.com",
                phone_number="+923001234567",
                role_id=self.role_ids["INSTRUCTOR"],
            )
        )

        self.use_case = GetUserUseCase(self.repository)

    def create_roles(self):
        role_ids = {}

        for code, label in (
            ("ADMIN", "Administrator"),
            ("INSTRUCTOR", "Instructor"),
            ("LEARNER", "Learner"),
        ):
            role = self.role_repository.create(
                UserRoleEntity(id=None, code=code, label=label)
            )
            role_ids[code] = role.id

        return role_ids

    def test_returns_existing_user(self):
        user = self.use_case.get_user(self.created.id)

        self.assertEqual(
            user.email,
            "ahmed@studio.com",
        )

    def test_returns_user_with_correct_id(self):
        user = self.use_case.get_user(self.created.id)

        self.assertEqual(
            user.id,
            self.created.id,
        )

    def test_returns_user_with_correct_name(self):
        user = self.use_case.get_user(self.created.id)

        self.assertEqual(
            user.name,
            "Ahmed Khan",
        )

    def test_returns_user_with_correct_phone_number(self):
        user = self.use_case.get_user(self.created.id)

        self.assertEqual(
            user.phone_number,
            "+923001234567",
        )

    def test_returns_user_with_correct_role_id(self):
        user = self.use_case.get_user(self.created.id)

        self.assertEqual(
            user.role_id,
            self.role_ids["INSTRUCTOR"],
        )

    def test_returns_user_data_interface(self):
        user = self.use_case.get_user(self.created.id)

        self.assertIsInstance(
            user,
            UserDataInterface,
        )

    def test_raises_for_missing_user(self):
        with self.assertRaises(ValidationError):
            self.use_case.get_user(99999)

    def test_rejects_non_integer_id(self):
        with self.assertRaises(ValidationError):
            self.use_case.get_user("not-an-id")

    def test_rejects_zero_or_negative_id(self):
        with self.assertRaises(ValidationError):
            self.use_case.get_user(0)

        with self.assertRaises(ValidationError):
            self.use_case.get_user(-5)

    def test_single_user_returns_user_data(self):
        user = self.use_case.get_user(self.created.id)

        self.assertFalse(
            isinstance(user, list),
        )

        self.assertEqual(
            user.id,
            self.created.id,
        )


class GetUserUseCaseListTests(unittest.TestCase):

    """
    Collection retrieval.

    GetUserUseCase.get_all_users() returns the collection of users.
    """

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()

        self.repository = ConfigurationRepository.user_repository()
        self.role_repository = ConfigurationRepository.role_repository()
        self.role_ids = self.create_roles()

        create = CreateUserUseCase(
            self.repository,
            self.role_repository,
        )

        create.create_user(
            UserDataInterface(
                name="Admin One",
                email="admin1@studio.com",
                phone_number="+923001234568",
                role_id=self.role_ids["ADMIN"],
            )
        )

        create.create_user(
            UserDataInterface(
                name="Instructor One",
                email="instr1@studio.com",
                phone_number="+923001234569",
                role_id=self.role_ids["INSTRUCTOR"],
            )
        )

        create.create_user(
            UserDataInterface(
                name="Instructor Two",
                email="instr2@studio.com",
                phone_number="+923001234570",
                role_id=self.role_ids["INSTRUCTOR"],
            )
        )

        create.create_user(
            UserDataInterface(
                name="Learner One",
                email="learner1@studio.com",
                phone_number="+923001234571",
                role_id=self.role_ids["LEARNER"],
            )
        )

        self.use_case = GetUserUseCase(self.repository)

    def create_roles(self):
        role_ids = {}

        for code, label in (
            ("ADMIN", "Administrator"),
            ("INSTRUCTOR", "Instructor"),
            ("LEARNER", "Learner"),
        ):
            role = self.role_repository.create(
                UserRoleEntity(id=None, code=code, label=label)
            )
            role_ids[code] = role.id

        return role_ids

    def test_lists_all_users(self):
        users = self.use_case.get_all_users()

        self.assertEqual(
            len(users),
            4,
        )

    def test_lists_correct_users(self):
        users = self.use_case.get_all_users()

        emails = {
            user.email
            for user in users
        }

        self.assertEqual(
            emails,
            {
                "admin1@studio.com",
                "instr1@studio.com",
                "instr2@studio.com",
                "learner1@studio.com",
            },
        )

    def test_get_all_users_returns_list(self):
        users = self.use_case.get_all_users()

        self.assertIsInstance(
            users,
            list,
        )

    def test_get_all_users_returns_user_data_interfaces(self):
        users = self.use_case.get_all_users()

        self.assertTrue(
            all(
                isinstance(user, UserDataInterface)
                for user in users
            )
        )

    def test_get_all_users_returns_correct_role_ids(self):
        users = self.use_case.get_all_users()

        role_ids = {
            user.role_id
            for user in users
        }

        self.assertEqual(
            role_ids,
            {
                self.role_ids["ADMIN"],
                self.role_ids["INSTRUCTOR"],
                self.role_ids["LEARNER"],
            },
        )

    def test_raises_when_repository_returns_none(self):
        with patch.object(
            self.repository,
            "list_all",
            return_value=None,
        ):
            with self.assertRaises(ValidationError):
                self.use_case.get_all_users()


class GetUserUseCasePaginationTests(unittest.TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()

        self.repository = ConfigurationRepository.user_repository()

        self.use_case = GetUserUseCase(self.repository)

    def test_get_users_page_delegates_to_paginated_query(self):
        with patch.object(
            PaginatedQuery,
            "execute",
            return_value=sentinel.result,
        ) as mock_execute:

            result = self.use_case.get_users_page(
                limit=5,
                offset=10,
            )

        self.assertIs(
            result,
            sentinel.result,
        )

        mock_execute.assert_called_once()

    def test_get_users_page_passes_limit_and_offset(self):
        with patch.object(
            PaginatedQuery,
            "execute",
            return_value=sentinel.result,
        ) as mock_execute:

            self.use_case.get_users_page(
                limit=5,
                offset=10,
            )

        kwargs = mock_execute.call_args.kwargs

        self.assertEqual(
            kwargs["limit"],
            5,
        )

        self.assertEqual(
            kwargs["offset"],
            10,
        )

    def test_get_users_page_passes_repository_fetch_method(self):
        with patch.object(
            PaginatedQuery,
            "execute",
            return_value=sentinel.result,
        ) as mock_execute:

            self.use_case.get_users_page(
                limit=5,
                offset=10,
            )

        fetch_page = mock_execute.call_args.kwargs["fetch_page"]

        self.assertTrue(
            callable(fetch_page),
        )

        self.assertEqual(
            fetch_page.__self__,
            self.repository,
        )

    def test_get_users_page_passes_output_boundary(self):
        with patch.object(
            PaginatedQuery,
            "execute",
            return_value=sentinel.result,
        ) as mock_execute:

            self.use_case.get_users_page(
                limit=5,
                offset=10,
            )

        self.assertEqual(
            mock_execute.call_args.kwargs["output_boundary"],
            UserBoundaries.output_list_boundary,
        )


if __name__ == "__main__":
    unittest.main()
