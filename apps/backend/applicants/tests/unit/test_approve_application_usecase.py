import os
import unittest

os.environ.setdefault("REPOSITORY_BACKEND", "MEMORY")

from applicants.domain.application.usecases.approve_application import (
    ApproveApplicationUseCase,
)
from applicants.domain.entities.applicant import ApplicantEntity
from applicants.infrastructure.error_list.applicant_error_list import (
    ApplicantErrorList,
)
from common.exceptions.validation_error import ValidationError
from repo_configuration.config import ConfigurationRepository


class ApproveApplicationUseCaseTests(unittest.TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()
        self.repository = ConfigurationRepository.applicant_repository()
        self.use_case = ApproveApplicationUseCase(self.repository)
        self.pending = self.repository.create(
            ApplicantEntity(
                id=None,
                user_id=None,
                name="Pending Applicant",
                email="pending@studio.com",
                mobile="0300-1111111",
                cnic="3520211111111",
                province="punjab",
                gender="male",
                is_person_with_disability=False,
                segment="student",
                heard_about="social",
                application_status="PENDING",
                course_id=42,
            ),
        )

    def test_approves_pending_application(self):
        result = self.use_case.approve_application(self.pending.id)

        self.assertEqual(result.application_status, "APPROVED")
        stored = self.repository.get_by_id(self.pending.id)
        self.assertEqual(stored.application_status, "APPROVED")

    def test_rejects_not_found(self):
        with self.assertRaises(ValidationError):
            self.use_case.approve_application(9999)

    def test_rejects_non_pending(self):
        approved = self.repository.create(
            ApplicantEntity(
                id=None,
                user_id=None,
                name="Other",
                email="other@studio.com",
                mobile="",
                cnic="3520212222222",
                province="punjab",
                gender="male",
                is_person_with_disability=False,
                segment="student",
                heard_about="social",
                application_status="APPROVED",
                course_id=42,
            ),
        )

        with self.assertRaises(ValidationError) as ctx:
            self.use_case.approve_application(approved.id)

        self.assertEqual(
            ctx.exception.message,
            ApplicantErrorList.APPLICATION_NOT_PENDING,
        )