import os

os.environ["REPOSITORY_BACKEND"] = "MEMORY"

from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from courses.domain.entities.course import CourseEntity
from repo_configuration.config import ConfigurationRepository
from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.create_user import CreateUserUseCase
from users.models.user import User


class GuestApplicantRegisterViewTests(TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()
        self.client = APIClient()
        repo = ConfigurationRepository.course_repository()
        self.published = repo.create(
            CourseEntity(
                id=None,
                title="Published track",
                vendor_name="Pearson",
                passing_grade_label="Pass",
                status="published",
            ),
        )
        repo.create(
            CourseEntity(
                id=None,
                title="Draft track",
                vendor_name="Pearson",
                passing_grade_label="Pass",
                status="draft",
            ),
        )

    def _register_body(self, **overrides):
        body = {
            "name": "Guest Applicant",
            "cnic": "35202-1234567-8",
            "email": "guest@studio.com",
            "mobile": "0300-1234567",
            "province": "punjab",
            "gender": "male",
            "disability": "no",
            "segment": "student",
            "heard_about": "social",
            "course_id": self.published.id,
        }
        body.update(overrides)
        return body

    def test_guest_register_returns_pending_and_tokens(self):
        response = self.client.post(
            "/api/v1/applicants/",
            self._register_body(),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], "PENDING")
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertEqual(response.data["course_id"], self.published.id)

    def test_guest_register_rejects_missing_course_id(self):
        body = self._register_body()
        del body["course_id"]

        response = self.client.post(
            "/api/v1/applicants/",
            body,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class AdminCreateApplicantViewTests(TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()
        self.client = APIClient()
        self.admin = User.objects.create_superuser(
            email="applicants-admin@test.com",
            name="Applicants Admin",
            phone="+923001234568",
            password="test-pass-123",
        )
        self.learner = CreateUserUseCase(
            ConfigurationRepository.user_repository(),
            ConfigurationRepository.role_repository(),
        ).create_user(
            UserDataInterface(
                name="Existing Learner",
                email="learner@studio.com",
                phone="+923001234569",
                role_id=3,
            ),
        )

    def test_superuser_post_with_user_id_uses_create_path_without_course_id(self):
        self.client.force_authenticate(user=self.admin)
        body = {
            "user_id": self.learner.id,
            "name": "Admin Created Applicant",
            "email": "admin-created@studio.com",
            "mobile": "0300-9999999",
            "cnic": "35202-9999999-1",
            "province": "punjab",
            "gender": "male",
            "is_person_with_disability": False,
            "segment": "student",
            "heard_about": "social",
        }

        response = self.client.post(
            "/api/v1/applicants/",
            body,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["user_id"], self.learner.id)
        self.assertEqual(response.data.get("application_status"), "REGISTERED")