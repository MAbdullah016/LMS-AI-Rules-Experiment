import os
import unittest

os.environ["REPOSITORY_BACKEND"] = "MEMORY"

from courses.domain.application.interfaces.course_data import CourseDataInterface
from courses.domain.application.usecases.boundaries.course_boundaries import (
    CourseBoundaries,
)
from courses.domain.application.usecases.put_course import PutCourseUseCase
from courses.domain.entities.course import CourseEntity
from common.exceptions.validation_error import ValidationError
from repo_configuration.config import ConfigurationRepository


def _full_put_data(course: CourseEntity, **overrides) -> CourseDataInterface:
    data = CourseBoundaries.output_boundary(course)
    payload = {
        "id": data.id,
        "title": data.title,
        "vendor_name": data.vendor_name,
        "vue_exam_number": data.vue_exam_number,
        "passing_grade_label": data.passing_grade_label,
        "description": data.description,
        "sort_order": data.sort_order,
        "status": data.status,
        "slug": data.slug,
    }
    payload.update(overrides)
    return CourseDataInterface(**payload)


class PutCourseUseCaseTests(unittest.TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()
        self.repository = ConfigurationRepository.course_repository()
        self.use_case = PutCourseUseCase(self.repository)
        self.course = self.repository.create(
            CourseEntity(
                id=None,
                title="Draft course",
                vendor_name="Microsoft",
                passing_grade_label="700",
                status="draft",
            ),
        )

    def test_publishes_course(self):
        updated = self.use_case.put_course(
            _full_put_data(self.course, status="published"),
        )

        self.assertEqual(updated.status, "published")

    def test_rejects_archived_status_via_put(self):
        with self.assertRaises(ValidationError):
            self.use_case.put_course(
                _full_put_data(self.course, status="archived"),
            )

    def test_not_found(self):
        with self.assertRaises(ValidationError):
            self.use_case.put_course(
                _full_put_data(self.course, id=999),
            )