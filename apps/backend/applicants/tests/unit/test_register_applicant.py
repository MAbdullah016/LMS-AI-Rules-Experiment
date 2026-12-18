import unittest

from repo_configuration.config import ConfigurationRepository
from applicants.domain.application.interfaces.register_applicant_data import (
    RegisterApplicantDataInterface,
)
from applicants.domain.application.usecases.register_applicant import (
    RegisterApplicantUseCase,
)
from applicants.infrastructure.exceptions.applicant_conflict_error import (
    ApplicantConflictError,
)
from common.exceptions.validation_error import ValidationError
from courses.domain.entities.course import CourseEntity


class RegisterApplicantUseCaseTests(unittest.TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()
        self.repository = ConfigurationRepository.applicant_repository()
        self.course_repository = ConfigurationRepository.course_repository()
        self.use_case = RegisterApplicantUseCase(
            self.repository,
            self.course_repository,
        )
        self.published_course = self.course_repository.create(
            CourseEntity(
                id=None,
                title="Azure fundamentals",
                vendor_name="Microsoft",
                passing_grade_label="700",
                status="published",
            ),
        )
        self.draft_course = self.course_repository.create(
            CourseEntity(
                id=None,
                title="Draft only",
                vendor_name="AWS",
                passing_grade_label="Pass",
                status="draft",
            ),
        )

    def _valid_payload(self, **overrides):
        data = {
            "name": "Guest Applicant",
            "cnic": "35202-1234567-8",
            "email": "guest@studio.com",
            "mobile": "0300-1234567",
            "province": "punjab",
            "gender": "male",
            "disability": "no",
            "segment": "student",
            "heard_about": "social",
            "course_id": self.published_course.id,
        }
        data.update(overrides)
        return RegisterApplicantDataInterface(**data)

    def test_registers_guest_applicant_pending_with_course(self):
        result = self.use_case.register_applicant(self._valid_payload())

        self.assertEqual(result.status, "PENDING")
        self.assertIsNotNone(result.applicant_id)

        stored = self.repository.get_by_id(result.applicant_id)
        self.assertIsNone(stored.user_id)
        self.assertEqual(stored.email, "guest@studio.com")
        self.assertEqual(stored.application_status, "PENDING")
        self.assertEqual(stored.course_id, self.published_course.id)

    def test_rejects_missing_course_id(self):
        with self.assertRaises(ValidationError):
            self.use_case.register_applicant(
                self._valid_payload(course_id=None),
            )

    def test_rejects_unpublished_course_id(self):
        with self.assertRaises(ValidationError):
            self.use_case.register_applicant(
                self._valid_payload(course_id=self.draft_course.id),
            )

    def test_rejects_unknown_course_id(self):
        with self.assertRaises(ValidationError):
            self.use_case.register_applicant(
                self._valid_payload(course_id=99999),
            )

    def test_rejects_duplicate_cnic(self):
        self.use_case.register_applicant(self._valid_payload())

        with self.assertRaises(ApplicantConflictError) as ctx:
            self.use_case.register_applicant(
                self._valid_payload(
                    email="other@studio.com",
                    mobile="0301-1234567",
                    cnic="35202-1234567-8",
                )
            )

        self.assertEqual(ctx.exception.code, "DUPLICATE_CNIC")

    def test_rejects_duplicate_email(self):
        self.use_case.register_applicant(self._valid_payload())

        with self.assertRaises(ApplicantConflictError) as ctx:
            self.use_case.register_applicant(
                self._valid_payload(
                    cnic="3520212345679",
                    email="guest@studio.com",
                )
            )

        self.assertEqual(ctx.exception.code, "DUPLICATE_EMAIL")

    def test_rejects_duplicate_mobile(self):
        self.use_case.register_applicant(self._valid_payload())

        with self.assertRaises(ApplicantConflictError) as ctx:
            self.use_case.register_applicant(
                self._valid_payload(
                    cnic="3520212345679",
                    email="other@studio.com",
                    mobile="0300-1234567",
                )
            )

        self.assertEqual(ctx.exception.code, "DUPLICATE_MOBILE")

    def test_rejects_invalid_email(self):
        with self.assertRaises(ValidationError):
            self.use_case.register_applicant(
                self._valid_payload(email="not-an-email"),
            )