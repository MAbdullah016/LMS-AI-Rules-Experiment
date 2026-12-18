"""
Feature-check exam for A011-0 — courses admin API.
Try/See: docs/tasks/admin/A011-tasks.md A011-0; spec A-011 R-A01-01,04,11–13,15–17,20–22.
"""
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

ADMIN_LIST = "/api/v1/admin/courses/"
CATALOG_LIST = "/api/v1/catalog/courses/"

ADMIN_RESULT_KEYS = {
    "id",
    "title",
    "vendor_name",
    "vue_exam_number",
    "passing_grade_label",
    "description",
    "sort_order",
    "status",
    "slug",
}


class A0110FeatureCheckTests(TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()
        self.client = APIClient()
        repo = ConfigurationRepository.course_repository()

        self.draft = repo.create(
            CourseEntity(
                id=None,
                title="Admin draft",
                vendor_name="AWS",
                passing_grade_label="Pass",
                status="draft",
                slug="admin-draft",
            ),
        )
        self.published = repo.create(
            CourseEntity(
                id=None,
                title="Admin published",
                vendor_name="Microsoft",
                passing_grade_label="700",
                status="published",
                sort_order=1,
            ),
        )
        self.archived = repo.create(
            CourseEntity(
                id=None,
                title="Admin archived",
                vendor_name="Cisco",
                passing_grade_label="Pass",
                status="archived",
            ),
        )

        self.admin = User.objects.create_superuser(
            email="a011-check@test.com",
            name="A011 Check Admin",
            phone="+923009999999",
            password="check-pass-123",
        )

    def test_qa_admin_list_all_statuses(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.get(ADMIN_LIST)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 3)
        statuses = {row["status"] for row in response.data["results"]}
        self.assertEqual(statuses, {"draft", "published", "archived"})

    def test_qa_admin_detail_each_status_includes_slug(self):
        self.client.force_authenticate(user=self.admin)
        for course in (self.draft, self.published, self.archived):
            response = self.client.get(f"{ADMIN_LIST}{course.id}/")
            self.assertEqual(response.status_code, status.HTTP_200_OK)
            self.assertTrue(ADMIN_RESULT_KEYS.issubset(response.data.keys()))
        draft_resp = self.client.get(f"{ADMIN_LIST}{self.draft.id}/")
        self.assertEqual(draft_resp.data["slug"], "admin-draft")

    def test_qa_anonymous_admin_rejected(self):
        response = self.client.get(ADMIN_LIST)
        self.assertIn(
            response.status_code,
            (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN),
        )

        repo_count_before = len(
            ConfigurationRepository.course_repository()._courses,
        )
        post = self.client.post(
            ADMIN_LIST,
            {
                "title": "Blocked",
                "vendor_name": "X",
                "passing_grade_label": "Pass",
            },
            format="json",
        )
        self.assertIn(
            post.status_code,
            (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN),
        )
        self.assertEqual(
            len(ConfigurationRepository.course_repository()._courses),
            repo_count_before,
        )

    def test_qa_create_defaults_draft(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(
            ADMIN_LIST,
            {
                "title": "New admin course",
                "vendor_name": "Pearson",
                "passing_grade_label": "70%",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], "draft")

    def test_qa_put_publish_rejects_archived_status(self):
        self.client.force_authenticate(user=self.admin)
        publish = self.client.put(
            f"{ADMIN_LIST}{self.draft.id}/",
            _admin_put_body(self.draft, status="published"),
            format="json",
        )
        self.assertEqual(publish.status_code, status.HTTP_200_OK)
        self.assertEqual(publish.data["status"], "published")

        reject = self.client.put(
            f"{ADMIN_LIST}{self.draft.id}/",
            _admin_put_body(self.draft, status="archived"),
            format="json",
        )
        self.assertEqual(reject.status_code, status.HTTP_400_BAD_REQUEST)

    def test_qa_archive_route_only_path_to_archived(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(
            f"{ADMIN_LIST}{self.published.id}/archive/",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "archived")

    def test_qa_no_delete_endpoint(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.delete(f"{ADMIN_LIST}{self.draft.id}/")
        self.assertEqual(
            response.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    def test_regression_public_catalog_unchanged(self):
        response = self.client.get(CATALOG_LIST)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertNotIn("slug", response.data["results"][0])