import unittest

from repo_configuration.config import ConfigurationRepository
from activity.domain.application.usecases.record_activity import RecordActivityUseCase
from activity.domain.entities.activity import ActivityEntity
from apps.backend.activity.infrastructure.error_list.activity_validation_error import ActivityValidationError


class ActivityEntityTests(unittest.TestCase):
    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()

    def _code(self, **overrides):
        fields = dict(id=None, action="CREATED", module="USERS", message="Did a thing")
        fields.update(overrides)
        with self.assertRaises(ActivityValidationError) as cm:
            ActivityEntity(**fields)
        return cm.exception.code

    def test_whitespace_only_fields_are_rejected_with_specific_codes(self):
        self.assertEqual(self._code(action="  "), ActivityValidationError.ACTION_REQUIRED)
        self.assertEqual(self._code(module="  "), ActivityValidationError.MODULE_REQUIRED)
        self.assertEqual(self._code(message="  "), ActivityValidationError.MESSAGE_REQUIRED)

    def test_fields_are_stripped(self):
        e = ActivityEntity(id=None, action=" CREATED ", module=" USERS ", message="  hi  ")
        self.assertEqual((e.action, e.module, e.message), ("CREATED", "USERS", "hi"))

    def test_id_must_be_int(self):
        self.assertEqual(self._code(id="1"), ActivityValidationError.ACTIVITY_ID_INVALID_TYPE)
        self.assertEqual(self._code(id=True), ActivityValidationError.ACTIVITY_ID_INVALID_TYPE)

    def test_overlong_message_is_truncated_not_rejected(self):
        # An audit write must never fail (and take the real operation down
        # with it) just because a name made the message long.
        use_case = RecordActivityUseCase(ConfigurationRepository.activity_repository())
        saved = use_case.execute(action="CREATED", module="USERS", message="x" * 900)
        self.assertEqual(len(saved.message), 500)

    def test_record_cancelled_uses_cancelled_action(self):
        use_case = RecordActivityUseCase(ConfigurationRepository.activity_repository())
        self.assertEqual(use_case.record_cancelled(module="CLASSES", message="Cancelled Yoga").action, "CANCELLED")


if __name__ == "__main__":
    unittest.main()
