import os
import unittest

os.environ["REPOSITORY_BACKEND"] = "MEMORY"

from common.exceptions.validation_error import ValidationError
from courses.domain.application.usecases.get_course import GetCourseUseCase
from courses.domain.entities.course import CourseEntity
from repo_configuration.config import ConfigurationRepository


def _seed(repo, title, status, sort_order=0, **kwargs):
    course = CourseEntity(
        id=None,
        title=title,
        vendor_name=kwargs.get("vendor_name", "Microsoft"),
        passing_grade_label=kwargs.get("passing_grade_label", "70%"),
        sort_order=sort_order,
        status=status,
        vue_exam_number=kwargs.get("vue_exam_number"),
        description=kwargs.get("description"),
    )
    return repo.create(course)


class GetCourseUseCaseTests(unittest.TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()
        self.repository = ConfigurationRepository.course_repository()
        self.use_case = GetCourseUseCase(self.repository)

        self.draft = _seed(self.repository, "Draft course", "draft", sort_order=1)
        self.published_low = _seed(
            self.repository,
            "Published B",
            "published",
            sort_order=2,
        )
        self.published_high = _seed(
            self.repository,
            "Published A",
            "published",
            sort_order=1,
        )
        _seed(self.repository, "Archived course", "archived", sort_order=3)

    def test_published_page_excludes_non_published(self):
        page = self.use_case.get_published_courses_page(limit=10, offset=0)

        self.assertEqual(page.count, 2)
        titles = [row.title for row in page.results]
        self.assertEqual(
            titles,
            ["Published A", "Published B"],
        )

    def test_published_detail_returns_fields(self):
        course = self.use_case.get_published_course_by_id(
            self.published_high.id,
        )

        self.assertEqual(course.title, "Published A")
        self.assertEqual(course.vendor_name, "Microsoft")
        self.assertEqual(course.status, "published")
        self.assertEqual(course.sort_order, 1)

    def test_draft_id_not_available(self):
        with self.assertRaises(ValidationError):
            self.use_case.get_published_course_by_id(self.draft.id)

    def test_archived_id_not_available(self):
        with self.assertRaises(ValidationError):
            self.use_case.get_published_course_by_id(4)

    def test_unknown_id_not_available(self):
        with self.assertRaises(ValidationError):
            self.use_case.get_published_course_by_id(999)

    def test_admin_page_includes_every_status(self):
        page = self.use_case.get_admin_courses_page(limit=10, offset=0)

        self.assertEqual(page.count, 4)
        statuses = {row.status for row in page.results}
        self.assertEqual(
            statuses,
            {"draft", "published", "archived"},
        )

    def test_admin_detail_returns_draft(self):
        course = self.use_case.get_course_by_id_for_admin(self.draft.id)

        self.assertEqual(course.title, "Draft course")
        self.assertEqual(course.status, "draft")

    def test_admin_detail_not_found(self):
        with self.assertRaises(ValidationError):
            self.use_case.get_course_by_id_for_admin(999)