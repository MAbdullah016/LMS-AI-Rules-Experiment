import os
import unittest

os.environ.setdefault("REPOSITORY_BACKEND", "MEMORY")

from applicants.domain.application.usecases.reject_application import (
    RejectApplicationUseCase,
)
from applicants.domain.entities.applicant import ApplicantEntity
from applicants.infrastructure.error_list.applicant_error_list import (
    ApplicantErrorList,
)
from common.exceptions.validation_error import ValidationError
from repo_configuration.config import ConfigurationRepository


class RejectApplicationUseCaseTests(unittest.TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()
        self.repository = ConfigurationRepository.applicant_repository()
        self.use_case = RejectApplicationUseCase(self.repository)
        self.pending = self.repository.create(
            ApplicantEntity(
                id=None,
                user_id=None,
                name="Pending Applicant",
                email="pending2@studio.com",
                mobile="0300-2222222",
                cnic="3520213333333",
                province="punjab",
                gender="male",
                is_person_with_disability=False,
                segment="student",
                heard_about="social",
                application_status="PENDING",
                course_id=42,
            ),
        )

    def test_rejects_pending_with_reason(self):
        result = self.use_case.reject_application(
            self.pending.id,
            "Incomplete documentation",
        )

        self.assertEqual(result.application_status, "REJECTED")
        self.assertEqual(result.rejection_reason, "Incomplete documentation")
        stored = self.repository.get_by_id(self.pending.id)
        self.assertEqual(stored.application_status, "REJECTED")
        self.assertEqual(stored.rejection_reason, "Incomplete documentation")

    def test_requires_non_empty_reason(self):
        with self.assertRaises(ValidationError) as ctx:
            self.use_case.reject_application(self.pending.id, "   ")

        self.assertEqual(
            ctx.exception.message,
            ApplicantErrorList.REJECTION_REASON_REQUIRED,
        )

    def test_rejects_non_pending(self):
        rejected = self.repository.create(
            ApplicantEntity(
                id=None,
                user_id=None,
                name="Done",
                email="done@studio.com",
                mobile="",
                cnic="3520214444444",
                province="punjab",
                gender="male",
                is_person_with_disability=False,
                segment="student",
                heard_about="social",
                application_status="REJECTED",
                course_id=42,
                rejection_reason="Earlier",
            ),
        )

        with self.assertRaises(ValidationError) as ctx:
            self.use_case.reject_application(rejected.id, "Too late")

        self.assertEqual(
            ctx.exception.message,
            ApplicantErrorList.APPLICATION_NOT_PENDING,
        )