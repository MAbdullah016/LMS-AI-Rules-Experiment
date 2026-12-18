import os
import unittest

os.environ.setdefault("REPOSITORY_BACKEND", "MEMORY")

from applicants.domain.application.usecases.link_applicant_to_user import (
    LinkApplicantToUserUseCase,
)
from applicants.domain.entities.applicant import ApplicantEntity
from applicants.infrastructure.error_list.applicant_error_list import ApplicantErrorList
from common.exceptions.validation_error import ValidationError
from repo_configuration.config import ConfigurationRepository
from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.create_user import CreateUserUseCase


class LinkApplicantToUserUseCaseTests(unittest.TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()
        self.applicant_repository = ConfigurationRepository.applicant_repository()
        self.user_repository = ConfigurationRepository.user_repository()
        self.role_repository = ConfigurationRepository.role_repository()

        self.target_user = CreateUserUseCase(
            self.user_repository,
            self.role_repository,
        ).create_user(
            UserDataInterface(
                name="Target User",
                email="target@studio.com",
                phone="+923002222222",
                role_id=3,
            ),
        )

        self.approved = self.applicant_repository.create(
            ApplicantEntity(
                id=None,
                user_id=None,
                name="Approved Unlinked",
                email="approved-unlinked@studio.com",
                mobile="",
                cnic="3520210404040",
                province="punjab",
                gender="male",
                is_person_with_disability=False,
                segment="student",
                heard_about="social",
                application_status="APPROVED",
                course_id=4,
            ),
        )

        self.use_case = LinkApplicantToUserUseCase(
            self.applicant_repository,
            self.user_repository,
        )

    def test_links_approved_applicant_without_user(self):
        result = self.use_case.link_applicant_to_user(
            self.approved.id,
            self.target_user.id,
        )

        self.assertEqual(result.user_id, self.target_user.id)

    def test_rejects_pending_applicant(self):
        pending = self.applicant_repository.create(
            ApplicantEntity(
                id=None,
                user_id=None,
                name="Still Pending",
                email="still@studio.com",
                mobile="",
                cnic="3520210505050",
                province="punjab",
                gender="male",
                is_person_with_disability=False,
                segment="student",
                heard_about="social",
                application_status="PENDING",
                course_id=4,
            ),
        )

        with self.assertRaises(ValidationError) as ctx:
            self.use_case.link_applicant_to_user(pending.id, self.target_user.id)

        self.assertEqual(
            ctx.exception.message,
            ApplicantErrorList.APPLICATION_NOT_APPROVED,
        )