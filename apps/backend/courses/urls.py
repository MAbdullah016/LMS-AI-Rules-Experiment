from django.urls import path

from courses.views.admin_archive_course import AdminArchiveCourseView
from courses.views.admin_course import AdminCourseView
from courses.views.published_catalog import PublishedCatalogCourseView

urlpatterns = [
    path(
        "catalog/courses/",
        PublishedCatalogCourseView.as_view(),
        name="courses-published-catalog-list",
    ),
    path(
        "catalog/courses/<int:course_id>/",
        PublishedCatalogCourseView.as_view(),
        name="courses-published-catalog-detail",
    ),
    path(
        "admin/courses/",
        AdminCourseView.as_view(),
        name="courses-admin-list",
    ),
    path(
        "admin/courses/<int:course_id>/",
        AdminCourseView.as_view(),
        name="courses-admin-detail",
    ),
    path(
        "admin/courses/<int:course_id>/archive/",
        AdminArchiveCourseView.as_view(),
        name="courses-admin-archive",
    ),
]