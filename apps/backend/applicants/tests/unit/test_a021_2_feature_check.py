"""
Feature-check exam for A021-2 — admin list filter, detail, link, PUT guards.
"""
import os

os.environ["REPOSITORY_BACKEND"] = "MEMORY"

from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from applicants.domain.application.usecases.link_applicant_to_user import (
    LinkApplicantToUserUseCase,
)
from applicants.domain.entities.applicant import ApplicantEntity
from repo_configuration.config import ConfigurationRepository
from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.create_user import CreateUserUseCase
from users.models.user import User


class A0212FeatureCheckTests(TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()
        self.client = APIClient()
        repo = ConfigurationRepository.applicant_repository()
        self.pending = repo.create(
            ApplicantEntity(
                id=None,
                user_id=None,
                name="FC2 Pending",
                email="fc2-p@studio.com",
                mobile="",
                cnic="3520210808080",
                province="punjab",
                gender="male",
                is_person_with_disability=False,
                segment="student",
                heard_about="social",
                application_status="PENDING",
                course_id=12,
            ),
        )
        repo.create(
            ApplicantEntity(
                id=None,
                user_id=None,
                name="FC2 Approved",
                email="fc2-a@studio.com",
                mobile="",
                cnic="3520210909090",
                province="punjab",
                gender="male",
                is_person_with_disability=False,
                segment="student",
                heard_about="social",
                application_status="APPROVED",
                course_id=12,
            ),
        )
        self.admin = User.objects.create_superuser(
            email="fc-a0212@test.com",
            name="FC A0212",
            phone="+923006666666",
            password="check-pass-123",
        )

    def test_qa01_list_pending_filter(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get("/api/v1/applicants/?status=pending")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_qa02_detail_course_id(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get(f"/api/v1/applicants/{self.pending.id}/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["course_id"], 12)

    def test_qa03_link_use_case_approved(self):
        approved = ConfigurationRepository.applicant_repository().create(
            ApplicantEntity(
                id=None,
                user_id=None,
                name="Link Me",
                email="link-me@studio.com",
                mobile="",
                cnic="3520211010101",
                province="punjab",
                gender="male",
                is_person_with_disability=False,
                segment="student",
                heard_about="social",
                application_status="APPROVED",
                course_id=12,
            ),
        )
        user = CreateUserUseCase(
            ConfigurationRepository.user_repository(),
            ConfigurationRepository.role_repository(),
        ).create_user(
            UserDataInterface(
                name="Linker",
                email="linker@studio.com",
                phone="+923007777777",
                role_id=3,
            ),
        )

        result = LinkApplicantToUserUseCase(
            ConfigurationRepository.applicant_repository(),
            ConfigurationRepository.user_repository(),
        ).link_applicant_to_user(approved.id, user.id)

        self.assertEqual(result.user_id, user.id)