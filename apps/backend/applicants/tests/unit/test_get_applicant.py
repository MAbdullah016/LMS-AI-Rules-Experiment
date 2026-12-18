import os
import unittest

os.environ.setdefault("REPOSITORY_BACKEND", "MEMORY")

from applicants.domain.application.usecases.get_applicant import GetApplicantUseCase
from applicants.domain.entities.applicant import ApplicantEntity
from repo_configuration.config import ConfigurationRepository


class GetApplicantUseCaseTests(unittest.TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()
        self.repository = ConfigurationRepository.applicant_repository()
        self.use_case = GetApplicantUseCase(self.repository)

        self.pending = self.repository.create(
            ApplicantEntity(
                id=None,
                user_id=None,
                name="Pending One",
                email="p1@studio.com",
                mobile="",
                cnic="3520210101010",
                province="punjab",
                gender="male",
                is_person_with_disability=False,
                segment="student",
                heard_about="social",
                application_status="PENDING",
                course_id=9,
            ),
        )
        self.repository.create(
            ApplicantEntity(
                id=None,
                user_id=None,
                name="Approved One",
                email="a1@studio.com",
                mobile="",
                cnic="3520210202020",
                province="punjab",
                gender="male",
                is_person_with_disability=False,
                segment="student",
                heard_about="social",
                application_status="APPROVED",
                course_id=9,
            ),
        )

    def test_list_filter_pending_only(self):
        page = self.use_case.get_applicants_page(
            10,
            0,
            application_status="pending",
        )

        self.assertEqual(page.count, 1)
        self.assertEqual(page.results[0].id, self.pending.id)
        self.assertEqual(page.results[0].application_status, "PENDING")

    def test_get_by_id_includes_course_id(self):
        detail = self.use_case.get_applicant(self.pending.id)

        self.assertEqual(detail.course_id, 9)