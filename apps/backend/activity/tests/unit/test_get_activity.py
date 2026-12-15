import unittest

from repo_configuration.config import ConfigurationRepository

from activity.domain.application.usecases.get_activity import GetActivityUseCase
from activity.domain.application.usecases.record_activity import RecordActivityUseCase
from apps.backend.activity.infrastructure.error_list.activity_validation_error import ActivityValidationError

from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.create_user import CreateUserUseCase

class GetActivityUseCaseTests(unittest.TestCase):
    def setUp(self):
        self.user_repository = ConfigurationRepository.user_repository()
        self.role_repository = ConfigurationRepository.role_repository()
        self.repository = ConfigurationRepository.activity_repository()

        self.ahmed = CreateUserUseCase(
            self.user_repository,
            self.role_repository,
        ).execute(
            UserDataInterface(
                name="Ahmed",
                email="ahmed@studio.com",
                password="Password1",
                role_id=1,
            )
        )

        self.sarah = CreateUserUseCase(
            self.user_repository,
            self.role_repository,
        ).execute(
            UserDataInterface(
                name="Sarah",
                email="sarah@studio.com",
                password="Password1",
                role_id=1,
            )
        )

        RecordActivityUseCase(
            self.repository,
            actor=self.ahmed,
        ).execute(
            action="CREATED",
            module="USERS",
            message="Created John",
        )

        RecordActivityUseCase(
            self.repository,
            actor=self.sarah,
        ).execute(
            action="UPDATED",
            module="BRANCHES",
            message="Updated Mumbai branch",
        )

        RecordActivityUseCase(
            self.repository,
            actor=self.ahmed,
        ).execute(
            action="CREATED",
            module="USERS",
            message="Created Jane",
        )

        self.use_case = GetActivityUseCase(self.repository)

    def test_lists_all_records_most_recent_first(self):
        records = self.use_case.execute()

        self.assertEqual(len(records), 3)
        self.assertEqual(records[0].message, "Created Jane")

    def test_filters_by_module(self):
        records = self.use_case.execute(module="USERS")

        self.assertEqual(len(records), 2)

    def test_filters_by_actor(self):
        records = self.use_case.execute(actor_id=self.sarah.id)

        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].actor_name, "Sarah")

    def test_returns_single_record_by_id(self):
        record = self.use_case.execute(activity_id=1)

        self.assertEqual(record.message, "Created John")

    def test_raises_for_missing_record(self):
        with self.assertRaises(ActivityValidationError):
            self.use_case.execute(activity_id=999)


if __name__ == "__main__":
    unittest.main()