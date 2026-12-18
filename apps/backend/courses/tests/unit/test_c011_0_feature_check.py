"""
Feature-check exam for C011-0 — public published catalog API.
Try/See: docs/tasks/student/C011-tasks.md C011-0; spec C-011 R-C01-22–26.
"""
import os

os.environ["REPOSITORY_BACKEND"] = "MEMORY"

from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from courses.domain.entities.course import CourseEntity
from repo_configuration.config import ConfigurationRepository

CATALOG_LIST = "/api/v1/catalog/courses/"
REQUIRED_RESULT_KEYS = {
    "id",
    "title",
    "vendor_name",
    "vue_exam_number",
    "passing_grade_label",
    "description",
    "sort_order",
    "status",
}


class C0110FeatureCheckTests(TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()
        self.client = APIClient()
        repo = ConfigurationRepository.course_repository()

        repo.create(
            CourseEntity(
                id=None,
                title="Draft only",
                vendor_name="AWS",
                passing_grade_label="Pass",
                status="draft",
                sort_order=5,
            ),
        )
        repo.create(
            CourseEntity(
                id=None,
                title="Second published",
                vendor_name="Microsoft",
                passing_grade_label="700/1000",
                status="published",
                sort_order=2,
            ),
        )
        self.published = repo.create(
            CourseEntity(
                id=None,
                title="First published",
                vendor_name="Microsoft",
                passing_grade_label="700/1000",
                status="published",
                sort_order=1,
                vue_exam_number="AZ-104",
                description="Syllabus text",
            ),
        )
        self.archived = repo.create(
            CourseEntity(
                id=None,
                title="Retired",
                vendor_name="Cisco",
                passing_grade_label="Pass",
                status="archived",
                sort_order=0,
            ),
        )

    def test_qa_list_published_only_sorted(self):
        response = self.client.get(CATALOG_LIST)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)
        results = response.data["results"]
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0]["title"], "First published")
        self.assertEqual(results[1]["title"], "Second published")
        for row in results:
            self.assertEqual(row["status"], "published")
            self.assertTrue(REQUIRED_RESULT_KEYS.issubset(row.keys()))

    def test_qa_detail_published_contract(self):
        response = self.client.get(f"{CATALOG_LIST}{self.published.id}/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(REQUIRED_RESULT_KEYS.issubset(response.data.keys()))
        self.assertEqual(response.data["title"], "First published")
        self.assertEqual(response.data["vue_exam_number"], "AZ-104")
        self.assertEqual(response.data["description"], "Syllabus text")

    def test_qa_detail_draft_archived_missing_not_available(self):
        for course_id in (1, self.archived.id, 99999):
            response = self.client.get(f"{CATALOG_LIST}{course_id}/")
            self.assertEqual(
                response.status_code,
                status.HTTP_400_BAD_REQUEST,
                msg=f"course_id={course_id}",
            )

    def test_qa_post_rejected(self):
        response = self.client.post(CATALOG_LIST, {"title": "Hack"})
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)