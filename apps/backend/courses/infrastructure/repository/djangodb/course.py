from typing import Optional

from common.pagination.pagination import PaginatedEntityPage, PaginatedRepository
from courses.domain.entities.course import CourseEntity
from courses.models.course import Course as CourseModel
from courses.operations.course import CourseOperations


def _to_entity(model: CourseModel) -> CourseEntity:
    return CourseEntity(
        id=model.id,
        title=model.title,
        vendor_name=model.vendor_name,
        passing_grade_label=model.passing_grade_label,
        sort_order=model.sort_order,
        status=model.status,
        vue_exam_number=model.vue_exam_number,
        description=model.description,
        slug=model.slug,
    )


class DjangoCourseRepository:

    def create(self, course: CourseEntity) -> CourseEntity:
        model = CourseOperations.create_course(course)
        return _to_entity(model)

    def get_by_id(self, course_id: int) -> Optional[CourseEntity]:
        try:
            return _to_entity(CourseOperations.get_course_by_id(course_id))
        except CourseModel.DoesNotExist:
            return None

    def get_paginated_published_courses(
        self,
        limit: int,
        offset: int,
    ) -> PaginatedEntityPage[CourseEntity]:
        return PaginatedRepository.execute(
            fetch_page=CourseOperations.list_published_paginated,
            to_entity=_to_entity,
            limit=limit,
            offset=offset,
        )

    def get_paginated_all_courses(
        self,
        limit: int,
        offset: int,
    ) -> PaginatedEntityPage[CourseEntity]:
        return PaginatedRepository.execute(
            fetch_page=CourseOperations.list_all_paginated,
            to_entity=_to_entity,
            limit=limit,
            offset=offset,
        )

    def update(self, course: CourseEntity) -> CourseEntity:
        model = CourseOperations.update_course(course)
        return _to_entity(model)