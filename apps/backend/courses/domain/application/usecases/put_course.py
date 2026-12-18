from courses.domain.application.interfaces.course_data import CourseDataInterface
from courses.domain.application.usecases.boundaries.course_boundaries import CourseBoundaries
from courses.infrastructure.error_list.course_error_list import CourseErrorList
from common.exceptions.validation_error import ValidationError


class PutCourseUseCase:

    def __init__(self, course_repository):
        self.course_repository = course_repository

    def put_course(self, course_data: CourseDataInterface) -> CourseDataInterface:
        
        if course_data.status == "archived":
            ValidationError.raise_error(
                CourseErrorList.ARCHIVED_STATUS_VIA_PUT,
            )

        entity = CourseBoundaries.input_boundary(course_data)

        existing = self.course_repository.get_by_id(entity.id)

        if existing is None:
            ValidationError.raise_error(CourseErrorList.COURSE_NOT_FOUND)

        updated = self.course_repository.update(entity)
        result = CourseBoundaries.output_boundary(updated)
        return result