import os

os.environ["REPOSITORY_BACKEND"] = "MEMORY"

from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from courses.domain.application.usecases.boundaries.course_boundaries import (
    CourseBoundaries,
)
from courses.domain.entities.course import CourseEntity
from repo_configuration.config import ConfigurationRepository
from users.models.user import User


def _admin_put_body(course: CourseEntity, **overrides) -> dict:
    data = CourseBoundaries.output_boundary(course)
    body = {
        "title": data.title,
        "vendor_name": data.vendor_name,
        "vue_exam_number": data.vue_exam_number,
        "passing_grade_label": data.passing_grade_label,
        "description": data.description,
        "sort_order": data.sort_order,
        "status": data.status,
        "slug": data.slug,
    }
    body.update(overrides)
    return body


class AdminCourseViewTests(TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()
        self.client = APIClient()
        repo = ConfigurationRepository.course_repository()

        self.draft = repo.create(
            CourseEntity(
                id=None,
                title="Draft row",
                vendor_name="AWS",
                passing_grade_label="Pass",
                status="draft",
                slug="draft-slug",
            ),
        )
        self.published = repo.create(
            CourseEntity(
                id=None,
                title="Live row",
                vendor_name="Microsoft",
                passing_grade_label="700",
                status="published",
                sort_order=1,
            ),
        )
        self.archived = repo.create(
            CourseEntity(
                id=None,
                title="Old row",
                vendor_name="Cisco",
                passing_grade_label="Pass",
                status="archived",
            ),
        )

        self.admin = User.objects.create_superuser(
            email="catalog-admin@test.com",
            name="Catalog Admin",
            phone="+923001234567",
            password="test-pass-123",
        )

    def test_anonymous_list_forbidden(self):
        response = self.client.get("/api/v1/admin/courses/")

        self.assertIn(
            response.status_code,
            (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN),
        )

    def test_admin_list_includes_all_statuses(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.get("/api/v1/admin/courses/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 3)
        statuses = {row["status"] for row in response.data["results"]}
        self.assertEqual(statuses, {"draft", "published", "archived"})

    def test_admin_detail_includes_slug(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.get(
            f"/api/v1/admin/courses/{self.draft.id}/",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["slug"], "draft-slug")

    def test_create_defaults_to_draft(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(
            "/api/v1/admin/courses/",
            {
                "title": "Created course",
                "vendor_name": "Pearson",
                "passing_grade_label": "70%",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], "draft")

    def test_put_publishes(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.put(
            f"/api/v1/admin/courses/{self.draft.id}/",
            _admin_put_body(self.draft, status="published"),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "published")

    def test_put_archived_status_rejected(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.put(
            f"/api/v1/admin/courses/{self.draft.id}/",
            _admin_put_body(self.draft, status="archived"),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_archive_route(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(
            f"/api/v1/admin/courses/{self.published.id}/archive/",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "archived")

    def test_delete_not_allowed(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.delete(
            f"/api/v1/admin/courses/{self.draft.id}/",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    def test_public_catalog_unchanged(self):
        response = self.client.get("/api/v1/catalog/courses/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertNotIn("slug", response.data["results"][0])