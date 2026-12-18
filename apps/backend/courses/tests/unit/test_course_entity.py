import os
import unittest

os.environ["REPOSITORY_BACKEND"] = "MEMORY"

from common.exceptions.validation_error import ValidationError
from courses.domain.entities.course import CourseEntity
from courses.infrastructure.error_list.course_error_list import CourseErrorList


class CourseEntityTests(unittest.TestCase):

    def test_valid_published_course(self):
        entity = CourseEntity(
            id=1,
            title="Azure track",
            vendor_name="Microsoft",
            passing_grade_label="700/1000",
            status="published",
            sort_order=2,
        )
        self.assertEqual(entity.title, "Azure track")
        self.assertEqual(entity.status, "published")

    def test_title_required(self):
        with self.assertRaises(ValidationError) as ctx:
            CourseEntity(
                id=None,
                title="  ",
                vendor_name="Microsoft",
                passing_grade_label="Pass",
            )
        self.assertEqual(ctx.exception.message, CourseErrorList.TITLE_REQUIRED)

    def test_invalid_status_rejected(self):
        with self.assertRaises(ValidationError):
            CourseEntity(
                id=None,
                title="Track",
                vendor_name="Microsoft",
                passing_grade_label="Pass",
                status="retired",
            )

    def test_sort_order_rejects_boolean(self):
        with self.assertRaises(ValidationError) as ctx:
            CourseEntity(
                id=None,
                title="Track",
                vendor_name="Microsoft",
                passing_grade_label="Pass",
                sort_order=True,
            )
        self.assertEqual(
            ctx.exception.message,
            CourseErrorList.SORT_ORDER_INVALID_TYPE,
        )