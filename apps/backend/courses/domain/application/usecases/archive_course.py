from courses.domain.application.interfaces.course_data import CourseDataInterface
from courses.domain.application.usecases.boundaries.course_boundaries import CourseBoundaries
from courses.infrastructure.error_list.course_error_list import CourseErrorList
from common.exceptions.validation_error import ValidationError


class ArchiveCourseUseCase:

    def __init__(self, course_repository):
        self.course_repository = course_repository

    def archive_course(self, course_id) -> CourseDataInterface:
        existing = self.course_repository.get_by_id(course_id)

        if existing is None:
            ValidationError.raise_error(CourseErrorList.COURSE_NOT_FOUND)

        if existing.status == "archived":
            ValidationError.raise_error(CourseErrorList.COURSE_ALREADY_ARCHIVED)

        existing.status = "archived"
        updated = self.course_repository.update(existing)
        return CourseBoundaries.output_boundary(updated)