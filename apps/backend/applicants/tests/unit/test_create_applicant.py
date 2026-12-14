import unittest

from repo_configuration.config import ConfigurationRepository
from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.create_user import CreateUserUseCase
from applicants.domain.application.interfaces.applicant_data import ApplicantDataInterface
from applicants.domain.application.usecases.create_applicant import CreateApplicantUseCase
from common.exceptions.validation_error import ValidationError


class CreateApplicantUseCaseTests(unittest.TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()
        self.user_repository = ConfigurationRepository.user_repository()
        self.role_repository = ConfigurationRepository.role_repository()
        self.applicant_repository = ConfigurationRepository.applicant_repository()

        self.user = CreateUserUseCase(
            self.user_repository,
            self.role_repository,
        ).create_user(
            UserDataInterface(
                name="Applicant User",
                email="applicant@studio.com",
                phone="+923001234567",
                role_id=3,
            )
        )

        self.use_case = CreateApplicantUseCase(
            self.applicant_repository,
            self.user_repository,
        )

    def test_creates_applicant(self):
        result = self.use_case.create_applicant(
            ApplicantDataInterface(
                user_id=self.user.id,
                cnic="3520212345678",
                province="punjab",
                gender="male",
                is_person_with_disability=False,
                segment="student",
                heard_about="social",
            )
        )

        self.assertIsNotNone(result.id)
        self.assertEqual(result.cnic, "3520212345678")

    def test_rejects_missing_user(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_applicant(
                ApplicantDataInterface(
                    user_id=9999,
                    cnic="3520212345679",
                    province="punjab",
                    gender="male",
                    is_person_with_disability=False,
                    segment="student",
                    heard_about="social",
                )
            )

    def test_rejects_duplicate_cnic(self):
        self.use_case.create_applicant(
            ApplicantDataInterface(
                user_id=self.user.id,
                cnic="3520212345678",
                province="punjab",
                gender="male",
                is_person_with_disability=False,
                segment="student",
                heard_about="social",
            )
        )

        other_user = CreateUserUseCase(
            self.user_repository,
            self.role_repository,
        ).create_user(
            UserDataInterface(
                name="Other",
                email="other@studio.com",
                phone="+923001234568",
                role_id=3,
            )
        )

        with self.assertRaises(ValidationError):
            self.use_case.create_applicant(
                ApplicantDataInterface(
                    user_id=other_user.id,
                    cnic="3520212345678",
                    province="sindh",
                    gender="female",
                    is_person_with_disability=True,
                    segment="freelancer",
                    heard_about="institution",
                )
            )