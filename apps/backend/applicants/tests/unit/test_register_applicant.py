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


class RegisterApplicantUseCaseTests(unittest.TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()
        self.repository = ConfigurationRepository.applicant_repository()
        self.use_case = RegisterApplicantUseCase(self.repository)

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
        }
        data.update(overrides)
        return RegisterApplicantDataInterface(**data)

    def test_registers_guest_applicant(self):
        result = self.use_case.register_applicant(self._valid_payload())

        self.assertEqual(result.status, "ELIGIBLE")
        self.assertIsNotNone(result.applicant_id)

        stored = self.repository.get_by_id(result.applicant_id)
        self.assertIsNone(stored.user_id)
        self.assertEqual(stored.email, "guest@studio.com")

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