import os

os.environ["REPOSITORY_BACKEND"] = "MEMORY"

from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from applicants.domain.entities.applicant import ApplicantEntity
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


class ApplicantReviewViewTests(TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()
        self.client = APIClient()
        repo = ConfigurationRepository.applicant_repository()
        self.pending = repo.create(
            ApplicantEntity(
                id=None,
                user_id=None,
                name="Review Applicant",
                email="review@studio.com",
                mobile="0300-3333333",
                cnic="3520215555555",
                province="punjab",
                gender="male",
                is_person_with_disability=False,
                segment="student",
                heard_about="social",
                application_status="PENDING",
                course_id=7,
            ),
        )
        self.approved = repo.create(
            ApplicantEntity(
                id=None,
                user_id=None,
                name="Already Approved",
                email="approved@studio.com",
                mobile="",
                cnic="3520216666666",
                province="punjab",
                gender="male",
                is_person_with_disability=False,
                segment="student",
                heard_about="social",
                application_status="APPROVED",
                course_id=7,
            ),
        )
        self.admin = User.objects.create_superuser(
            email="review-admin@test.com",
            name="Review Admin",
            phone="+923003333333",
            password="test-pass-123",
        )
        self.viewer = User.objects.create_user(
            email="viewer@test.com",
            name="Viewer",
            phone="+923004444444",
            password="test-pass-123",
        )

    def test_superuser_approve_pending(self):
        users_before = User.objects.count()
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            f"/api/v1/applicants/{self.pending.id}/approve/",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["application_status"], "APPROVED")
        self.assertEqual(User.objects.count(), users_before)

    def test_superuser_reject_pending_with_reason(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            f"/api/v1/applicants/{self.pending.id}/reject/",
            {"reason": "Did not meet criteria"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["application_status"], "REJECTED")
        self.assertEqual(
            response.data["rejection_reason"],
            "Did not meet criteria",
        )

    def test_approve_non_pending_rejected(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            f"/api/v1/applicants/{self.approved.id}/approve/",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_reject_non_pending_rejected(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            f"/api/v1/applicants/{self.approved.id}/reject/",
            {"reason": "Too late"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_non_superuser_forbidden(self):
        self.client.force_authenticate(user=self.viewer)

        approve = self.client.post(
            f"/api/v1/applicants/{self.pending.id}/approve/",
        )
        self.assertIn(
            approve.status_code,
            (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN),
        )

        reject = self.client.post(
            f"/api/v1/applicants/{self.pending.id}/reject/",
            {"reason": "Blocked"},
            format="json",
        )
        self.assertIn(
            reject.status_code,
            (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN),
        )

        stored = ConfigurationRepository.applicant_repository().get_by_id(
            self.pending.id,
        )
        self.assertEqual(stored.application_status, "PENDING")


class ApplicantAdminListDetailViewTests(TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()
        self.client = APIClient()
        repo = ConfigurationRepository.applicant_repository()
        self.pending = repo.create(
            ApplicantEntity(
                id=None,
                user_id=None,
                name="List Pending",
                email="list-pending@studio.com",
                mobile="",
                cnic="3520210606060",
                province="punjab",
                gender="male",
                is_person_with_disability=False,
                segment="student",
                heard_about="social",
                application_status="PENDING",
                course_id=99,
            ),
        )
        repo.create(
            ApplicantEntity(
                id=None,
                user_id=None,
                name="List Approved",
                email="list-approved@studio.com",
                mobile="",
                cnic="3520210707070",
                province="punjab",
                gender="male",
                is_person_with_disability=False,
                segment="student",
                heard_about="social",
                application_status="APPROVED",
                course_id=99,
            ),
        )
        self.admin = User.objects.create_superuser(
            email="list-admin@test.com",
            name="List Admin",
            phone="+923005555555",
            password="test-pass-123",
        )

    def test_list_status_pending_filter(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get("/api/v1/applicants/?status=pending")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["application_status"], "PENDING")

    def test_detail_includes_course_id(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get(f"/api/v1/applicants/{self.pending.id}/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["course_id"], 99)