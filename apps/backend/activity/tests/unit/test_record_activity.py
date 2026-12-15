import unittest

from repo_configuration.config import ConfigurationRepository

from activity.domain.application.usecases.record_activity import RecordActivityUseCase
from apps.backend.activity.infrastructure.error_list.activity_validation_error import ActivityValidationError

from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.create_user import CreateUserUseCase

class RecordActivityUseCaseTests(unittest.TestCase):
    def setUp(self):
        self.user_repository = ConfigurationRepository.user_repository()
        self.role_repository = ConfigurationRepository.role_repository()
        self.repository = ConfigurationRepository.activity_repository()

        self.ahmed = CreateUserUseCase(
            self.user_repository,
            self.role_repository,
        ).execute(
            UserDataInterface(
                name="Ahmed Khan",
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

    def test_records_activity_with_assigned_id(self):
        use_case = RecordActivityUseCase(
            self.repository,
            actor=self.ahmed,
        )

        record = use_case.execute(
            action="CREATED",
            module="USERS",
            message="Created user John Doe",
        )

        self.assertIsNotNone(record.id)
        self.assertEqual(record.actor_id, self.ahmed.id)
        self.assertEqual(record.actor_name, "Ahmed Khan")

    def test_defaults_actor_name_to_system_when_no_actor(self):
        use_case = RecordActivityUseCase(self.repository)

        record = use_case.execute(
            action="LOGIN",
            module="AUTH",
            message="Ahmed Khan logged in",
        )

        self.assertIsNone(record.actor_id)
        self.assertEqual(record.actor_name, "System")

    def test_records_optional_fields(self):
        use_case = RecordActivityUseCase(
            self.repository,
            actor=self.sarah,
        )

        record = use_case.execute(
            action="UPDATED",
            module="USERS",
            message="Updated user",
            entity_type="USER",
            entity_id="42",
        )

        self.assertEqual(record.entity_type, "USER")
        self.assertEqual(record.entity_id, "42")

    def test_rejects_missing_message(self):
        use_case = RecordActivityUseCase(self.repository)

        with self.assertRaises(ActivityValidationError):
            use_case.execute(
                action="CREATED",
                module="USERS",
                message="",
            )


class RecordActivityConvenienceMethodTests(unittest.TestCase):
    """record_created/record_updated/record_deactivated fill in the
    appropriate action and delegate to execute().
    """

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
                email="ahmed2@studio.com",
                password="Password1",
                role_id=1,
            )
        )

    def test_record_created_sets_created_action(self):
        use_case = RecordActivityUseCase(
            self.repository,
            actor=self.ahmed,
        )

        record = use_case.record_created(
            module="USERS",
            message="Created X",
        )

        self.assertEqual(record.action, "CREATED")
        self.assertEqual(record.actor_name, "Ahmed")

    def test_record_updated_sets_updated_action(self):
        use_case = RecordActivityUseCase(
            self.repository,
            actor=self.ahmed,
        )

        record = use_case.record_updated(
            module="USERS",
            message="Updated X",
        )

        self.assertEqual(record.action, "UPDATED")
        self.assertEqual(record.actor_name, "Ahmed")

    def test_record_deactivated_sets_deactivated_action(self):
        use_case = RecordActivityUseCase(self.repository)

        record = use_case.record_deactivated(
            module="USERS",
            message="Deactivated X",
        )

        self.assertEqual(record.action, "DEACTIVATED")
        self.assertEqual(record.actor_name, "System")


if __name__ == "__main__":
    unittest.main()