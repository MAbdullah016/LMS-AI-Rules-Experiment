import os
import unittest

os.environ["REPOSITORY_BACKEND"] = "MEMORY"

from courses.domain.application.interfaces.course_data import CourseDataInterface
from courses.domain.application.usecases.create_course import CreateCourseUseCase
from common.exceptions.validation_error import ValidationError
from repo_configuration.config import ConfigurationRepository


class CreateCourseUseCaseTests(unittest.TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()
        self.repository = ConfigurationRepository.course_repository()
        self.use_case = CreateCourseUseCase(self.repository)

    def test_defaults_status_to_draft(self):
        created = self.use_case.create_course(
            CourseDataInterface(
                title="New track",
                vendor_name="Pearson",
                passing_grade_label="70%",
            ),
        )

        self.assertEqual(created.status, "draft")
        self.assertIsNotNone(created.id)

    def test_persists_optional_slug(self):
        created = self.use_case.create_course(
            CourseDataInterface(
                title="Slug course",
                vendor_name="AWS",
                passing_grade_label="Pass",
                slug="aws-fundamentals",
                status="published",
            ),
        )

        self.assertEqual(created.slug, "aws-fundamentals")
        self.assertEqual(created.status, "published")

    def test_rejects_archived_on_create(self):
        with self.assertRaises(ValidationError):
            self.use_case.create_course(
                CourseDataInterface(
                    title="Bad",
                    vendor_name="X",
                    passing_grade_label="Pass",
                    status="archived",
                ),
            )