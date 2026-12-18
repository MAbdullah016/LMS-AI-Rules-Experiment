"""
Feature-check exam for A021-0 — guest applicant register API.
Try/See: docs/tasks/admin/A021-tasks.md A021-0; spec A-021 R-A021-01–06, R-A021-16–19.
"""
import os
import re
from pathlib import Path

os.environ["REPOSITORY_BACKEND"] = "MEMORY"

from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from courses.domain.entities.course import CourseEntity
from repo_configuration.config import ConfigurationRepository
from users.domain.application.interfaces.user_data import UserDataInterface
from users.domain.application.usecases.create_user import CreateUserUseCase
from users.models.user import User

REGISTER_URL = "/api/v1/applicants/"


class A0210FeatureCheckTests(TestCase):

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
        self.draft = repo.create(
            CourseEntity(
                id=None,
                title="Draft track",
                vendor_name="Pearson",
                passing_grade_label="Pass",
                status="draft",
            ),
        )

    def _guest_body(self, **overrides):
        body = {
            "name": "Feature Check Guest",
            "cnic": "35202-7777777-1",
            "email": "fc-guest@studio.com",
            "mobile": "0300-7777777",
            "province": "punjab",
            "gender": "male",
            "disability": "no",
            "segment": "student",
            "heard_about": "social",
            "course_id": self.published.id,
        }
        body.update(overrides)
        return body

    def test_qa01_guest_register_pending_with_course_and_tokens(self):
        """QA-01: published course_id → 201 PENDING, course_id, JWT pair."""
        response = self.client.post(
            REGISTER_URL,
            self._guest_body(),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], "PENDING")
        self.assertEqual(response.data["course_id"], self.published.id)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

        stored = ConfigurationRepository.applicant_repository().get_by_id(
            response.data["applicant_id"],
        )
        self.assertEqual(stored.application_status, "PENDING")
        self.assertEqual(stored.course_id, self.published.id)
        self.assertIsNone(stored.user_id)

    def test_qa02_guest_register_missing_course_id_rejected(self):
        """QA-02: missing course_id → 400; no applicant row."""
        count_before = len(
            ConfigurationRepository.applicant_repository()._applicants,
        )
        body = self._guest_body()
        del body["course_id"]

        response = self.client.post(REGISTER_URL, body, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            len(ConfigurationRepository.applicant_repository()._applicants),
            count_before,
        )

    def test_qa03_guest_register_draft_course_rejected(self):
        """QA-03: draft course_id → rejected (R-A021-03)."""
        response = self.client.post(
            REGISTER_URL,
            self._guest_body(course_id=self.draft.id),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_qa04_guest_register_unknown_course_rejected(self):
        """QA-04: unknown course_id → rejected."""
        response = self.client.post(
            REGISTER_URL,
            self._guest_body(course_id=99999),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_qa05_guest_register_duplicate_cnic_conflict(self):
        """QA-05: duplicate CNIC → conflict (R-A021-05)."""
        self.client.post(REGISTER_URL, self._guest_body(), format="json")

        response = self.client.post(
            REGISTER_URL,
            self._guest_body(
                email="other@studio.com",
                mobile="0301-8888888",
                cnic="35202-7777777-1",
            ),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)

    def test_qa06_guest_register_duplicate_email_conflict(self):
        """QA-06: duplicate email → conflict."""
        self.client.post(REGISTER_URL, self._guest_body(), format="json")

        response = self.client.post(
            REGISTER_URL,
            self._guest_body(
                cnic="35202-8888888-9",
                email="fc-guest@studio.com",
            ),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)

    def test_qa07_guest_register_duplicate_mobile_conflict(self):
        """QA-07: duplicate mobile → conflict."""
        self.client.post(REGISTER_URL, self._guest_body(), format="json")

        response = self.client.post(
            REGISTER_URL,
            self._guest_body(
                cnic="35202-9999999-0",
                email="other2@studio.com",
                mobile="0300-7777777",
            ),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)

    def test_qa08_superuser_create_with_user_id_not_guest_flow(self):
        """QA-08: superuser user_id path unchanged (R-A021-15 regression on register route)."""
        admin = User.objects.create_superuser(
            email="fc-admin@studio.com",
            name="FC Admin",
            phone="+923007777777",
            password="check-pass-123",
        )
        learner = CreateUserUseCase(
            ConfigurationRepository.user_repository(),
            ConfigurationRepository.role_repository(),
        ).create_user(
            UserDataInterface(
                name="Learner",
                email="learner-fc@studio.com",
                phone="+923008888888",
                role_id=3,
            ),
        )
        self.client.force_authenticate(user=admin)
        body = {
            "user_id": learner.id,
            "name": "Admin Created",
            "email": "admin-fc@studio.com",
            "mobile": "0300-6666666",
            "cnic": "35202-6666666-2",
            "province": "punjab",
            "gender": "male",
            "is_person_with_disability": False,
            "segment": "student",
            "heard_about": "social",
        }

        response = self.client.post(REGISTER_URL, body, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["user_id"], learner.id)
        self.assertEqual(response.data.get("application_status"), "REGISTERED")

    def test_qa09_guest_register_does_not_create_user_account(self):
        """QA-09: no new User row on guest register (R-A021-04, R-A021-16)."""
        user_count_before = User.objects.count()

        response = self.client.post(
            REGISTER_URL,
            self._guest_body(cnic="35202-5555555-3", email="no-user@studio.com"),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), user_count_before)

    def test_qa10_applicants_domain_has_no_django_imports(self):
        """QA-10: domain layer framework-free (R-A021-18)."""
        domain_root = Path(__file__).resolve().parents[2] / "domain"
        django_import = re.compile(r"^\s*(import django|from django)", re.MULTILINE)
        offenders = []
        for path in sorted(domain_root.rglob("*.py")):
            if django_import.search(path.read_text(encoding="utf-8")):
                offenders.append(str(path.relative_to(domain_root.parent)))
        self.assertEqual(offenders, [])