from common.exceptions.validation_error import ValidationError
from common.pagination.pagination import PaginatedQuery, PaginatedResult
from courses.domain.application.interfaces.course_data import CourseDataInterface
from courses.domain.application.usecases.boundaries.course_boundaries import CourseBoundaries
from courses.infrastructure.error_list.course_error_list import CourseErrorList


class GetCourseUseCase:

    def __init__(self, course_repository):
        self.course_repository = course_repository

    def get_published_courses_page(self, limit: int, offset: int) -> PaginatedResult[CourseDataInterface]:
        
        result = PaginatedQuery.paginated_query(
            fetch_page=self.course_repository.get_paginated_published_courses,
            limit=limit,
            offset=offset,
            output_boundary=CourseBoundaries.output_list_boundary,
        )
        return result

    def get_published_course_by_id(self, course_id) -> CourseDataInterface:
        course = self.course_repository.get_by_id(course_id)

        if course is None or course.status != "published":
            ValidationError.raise_error(CourseErrorList.COURSE_NOT_AVAILABLE)

        return CourseBoundaries.output_boundary(course)

    def get_admin_courses_page(self, limit: int, offset: int) -> PaginatedResult[CourseDataInterface]:
        
        result = PaginatedQuery.paginated_query(
            fetch_page=self.course_repository.get_paginated_all_courses,
            limit=limit,
            offset=offset,
            output_boundary=CourseBoundaries.output_list_boundary,
        )
        return result

    def get_course_by_id_for_admin(self, course_id) -> CourseDataInterface:
        course = self.course_repository.get_by_id(course_id)

        if course is None:
            ValidationError.raise_error(CourseErrorList.COURSE_NOT_FOUND)

        return CourseBoundaries.output_boundary(course)