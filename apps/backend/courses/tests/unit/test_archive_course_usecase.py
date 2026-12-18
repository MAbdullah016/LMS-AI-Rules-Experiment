import os
import unittest

os.environ["REPOSITORY_BACKEND"] = "MEMORY"

from courses.domain.application.usecases.archive_course import ArchiveCourseUseCase
from courses.domain.entities.course import CourseEntity
from common.exceptions.validation_error import ValidationError
from courses.infrastructure.error_list.course_error_list import CourseErrorList
from repo_configuration.config import ConfigurationRepository


class ArchiveCourseUseCaseTests(unittest.TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()
        self.repository = ConfigurationRepository.course_repository()
        self.use_case = ArchiveCourseUseCase(self.repository)
        self.course = self.repository.create(
            CourseEntity(
                id=None,
                title="Live course",
                vendor_name="Cisco",
                passing_grade_label="Pass",
                status="published",
            ),
        )

    def test_sets_archived(self):
        archived = self.use_case.archive_course(self.course.id)

        self.assertEqual(archived.status, "archived")

    def test_not_found(self):
        with self.assertRaises(ValidationError):
            self.use_case.archive_course(999)

    def test_rejects_already_archived(self):
        archived = self.use_case.archive_course(self.course.id)
        self.assertEqual(archived.status, "archived")

        with self.assertRaises(ValidationError) as ctx:
            self.use_case.archive_course(self.course.id)
        self.assertEqual(
            ctx.exception.message,
            CourseErrorList.COURSE_ALREADY_ARCHIVED,
        )