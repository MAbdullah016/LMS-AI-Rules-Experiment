import os

os.environ["REPOSITORY_BACKEND"] = "MEMORY"

from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from courses.domain.entities.course import CourseEntity
from repo_configuration.config import ConfigurationRepository


class PublishedCatalogCourseViewTests(TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()
        self.client = APIClient()
        repo = ConfigurationRepository.course_repository()

        self.draft = repo.create(
            CourseEntity(
                id=None,
                title="Hidden draft",
                vendor_name="AWS",
                passing_grade_label="Pass",
                status="draft",
            ),
        )
        self.published = repo.create(
            CourseEntity(
                id=None,
                title="Visible course",
                vendor_name="Microsoft",
                passing_grade_label="700/1000",
                status="published",
                sort_order=1,
                vue_exam_number="AZ-104",
                description="Learn Azure",
            ),
        )
        repo.create(
            CourseEntity(
                id=None,
                title="Old course",
                vendor_name="Cisco",
                passing_grade_label="Pass",
                status="archived",
            ),
        )

    def test_list_returns_only_published(self):
        response = self.client.get("/api/v1/catalog/courses/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(
            response.data["results"][0]["title"],
            "Visible course",
        )

    def test_detail_returns_published_course(self):
        response = self.client.get(
            f"/api/v1/catalog/courses/{self.published.id}/",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Visible course")
        self.assertEqual(response.data["vue_exam_number"], "AZ-104")
        self.assertEqual(response.data["status"], "published")

    def test_detail_draft_not_available(self):
        response = self.client.get(
            f"/api/v1/catalog/courses/{self.draft.id}/",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_post_not_allowed(self):
        response = self.client.post("/api/v1/catalog/courses/", {})

        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)