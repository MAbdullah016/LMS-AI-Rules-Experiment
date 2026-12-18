"""
Feature-check exam for A021-1 — approve/reject pending applications.
Try/See: docs/tasks/admin/A021-tasks.md A021-1; spec A-021 R-A021-07–09, R-A021-11.
"""
import os

os.environ["REPOSITORY_BACKEND"] = "MEMORY"

from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from applicants.domain.entities.applicant import ApplicantEntity
from repo_configuration.config import ConfigurationRepository
from users.models.user import User


class A0211FeatureCheckTests(TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()
        self.client = APIClient()
        repo = ConfigurationRepository.applicant_repository()
        self.pending = repo.create(
            ApplicantEntity(
                id=None,
                user_id=None,
                name="FC Pending",
                email="fc-pending@studio.com",
                mobile="0300-1212121",
                cnic="3520212121212",
                province="punjab",
                gender="male",
                is_person_with_disability=False,
                segment="student",
                heard_about="social",
                application_status="PENDING",
                course_id=3,
            ),
        )
        self.approved = repo.create(
            ApplicantEntity(
                id=None,
                user_id=None,
                name="FC Approved",
                email="fc-approved@studio.com",
                mobile="",
                cnic="3520213131313",
                province="punjab",
                gender="male",
                is_person_with_disability=False,
                segment="student",
                heard_about="social",
                application_status="APPROVED",
                course_id=3,
            ),
        )
        self.admin = User.objects.create_superuser(
            email="fc-a0211-admin@test.com",
            name="FC A0211 Admin",
            phone="+923001212121",
            password="check-pass-123",
        )
        self.viewer = User.objects.create_user(
            email="fc-viewer@test.com",
            name="FC Viewer",
            phone="+923001313131",
            password="check-pass-123",
        )

    def test_qa01_superuser_approve_pending(self):
        users_before = User.objects.count()
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            f"/api/v1/applicants/{self.pending.id}/approve/",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["application_status"], "APPROVED")
        self.assertEqual(User.objects.count(), users_before)

    def test_qa02_superuser_reject_with_reason(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            f"/api/v1/applicants/{self.pending.id}/reject/",
            {"reason": "Does not qualify"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["application_status"], "REJECTED")
        self.assertEqual(response.data["rejection_reason"], "Does not qualify")

    def test_qa03_approve_non_pending_400(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            f"/api/v1/applicants/{self.approved.id}/approve/",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_qa04_reject_non_pending_400(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            f"/api/v1/applicants/{self.approved.id}/reject/",
            {"reason": "Nope"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_qa05_non_superuser_forbidden(self):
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
            {"reason": "x"},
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