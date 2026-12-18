import os
import unittest

os.environ.setdefault("REPOSITORY_BACKEND", "MEMORY")

from applicants.domain.application.interfaces.applicant_data import ApplicantDataInterface
from applicants.domain.application.usecases.update_applicant import UpdateApplicantUseCase
from applicants.domain.entities.applicant import ApplicantEntity
from applicants.infrastructure.error_list.applicant_error_list import ApplicantErrorList
from common.exceptions.validation_error import ValidationError
from repo_configuration.config import ConfigurationRepository
from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.create_user import CreateUserUseCase


class UpdateApplicantUseCaseTests(unittest.TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()
        self.applicant_repository = ConfigurationRepository.applicant_repository()
        self.user_repository = ConfigurationRepository.user_repository()
        self.role_repository = ConfigurationRepository.role_repository()

        self.user = CreateUserUseCase(
            self.user_repository,
            self.role_repository,
        ).create_user(
            UserDataInterface(
                name="Linked User",
                email="linked@studio.com",
                phone="+923001111111",
                role_id=3,
            ),
        )

        self.applicant = self.applicant_repository.create(
            ApplicantEntity(
                id=None,
                user_id=self.user.id,
                name="Workflow Applicant",
                email="wf@studio.com",
                mobile="0300-1010101",
                cnic="3520210303030",
                province="punjab",
                gender="male",
                is_person_with_disability=False,
                segment="student",
                heard_about="social",
                application_status="PENDING",
                course_id=2,
            ),
        )

        self.use_case = UpdateApplicantUseCase(
            self.applicant_repository,
            self.user_repository,
        )

    def test_rejects_application_status_change_via_put(self):
        with self.assertRaises(ValidationError) as ctx:
            self.use_case.update_applicant(
                ApplicantDataInterface(
                    id=self.applicant.id,
                    user_id=self.user.id,
                    name=self.applicant.name,
                    email=self.applicant.email,
                    mobile=self.applicant.mobile,
                    cnic=self.applicant.cnic,
                    province=self.applicant.province,
                    gender=self.applicant.gender,
                    is_person_with_disability=False,
                    segment=self.applicant.segment,
                    heard_about=self.applicant.heard_about,
                    application_status="APPROVED",
                ),
            )

        self.assertEqual(
            ctx.exception.message,
            ApplicantErrorList.APPLICATION_STATUS_UPDATE_FORBIDDEN,
        )