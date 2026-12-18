from typing import Dict, List, Optional

from common.pagination.pagination import PaginatedEntityPage
from courses.domain.entities.course import CourseEntity


class InMemoryCourseRepository:

    def __init__(self):
        self._courses: Dict[int, CourseEntity] = {}
        self._next_id = 1

    def create(self, course: CourseEntity) -> CourseEntity:
        course.id = self._next_id
        self._next_id += 1
        self._courses[course.id] = course
        return course

    def get_by_id(self, course_id: int) -> Optional[CourseEntity]:
        return self._courses.get(course_id)

    def _published_ordered(self) -> List[CourseEntity]:
        published = [
            course
            for course in self._courses.values()
            if course.status == "published"
        ]
        published.sort(key=lambda c: (c.sort_order, c.id or 0))
        return published

    def get_paginated_published_courses(
        self,
        limit: int,
        offset: int,
    ) -> PaginatedEntityPage[CourseEntity]:
        ordered = self._published_ordered()
        total = len(ordered)
        page = ordered[offset : offset + limit]
        return PaginatedEntityPage(items=page, total_count=total)

    def _all_ordered(self) -> List[CourseEntity]:
        ordered = list(self._courses.values())
        ordered.sort(key=lambda c: (c.sort_order, c.id or 0))
        return ordered

    def get_paginated_all_courses(
        self,
        limit: int,
        offset: int,
    ) -> PaginatedEntityPage[CourseEntity]:
        ordered = self._all_ordered()
        total = len(ordered)
        page = ordered[offset : offset + limit]
        return PaginatedEntityPage(items=page, total_count=total)

    def update(self, course: CourseEntity) -> CourseEntity:
        if course.id is None or course.id not in self._courses:
            raise KeyError(course.id)
        existing = self._courses[course.id]
        existing.title = course.title
        existing.vendor_name = course.vendor_name
        existing.passing_grade_label = course.passing_grade_label
        existing.sort_order = course.sort_order
        existing.status = course.status
        existing.vue_exam_number = course.vue_exam_number
        existing.description = course.description
        existing.slug = course.slug
        return existing

    def clear(self) -> None:
        self._courses.clear()
        self._next_id = 1