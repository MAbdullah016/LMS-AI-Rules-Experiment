from courses.domain.application.interfaces.course_data import CourseDataInterface
from courses.domain.application.usecases.boundaries.course_boundaries import CourseBoundaries
from courses.infrastructure.error_list.course_error_list import CourseErrorList
from common.exceptions.validation_error import ValidationError


class CreateCourseUseCase:

    def __init__(self, course_repository):
        self.course_repository = course_repository

    def create_course(self, course_data: CourseDataInterface) -> CourseDataInterface:
        if course_data.status == "archived":
            ValidationError.raise_error(CourseErrorList.INVALID_STATUS)

        entity = CourseBoundaries.input_boundary(course_data)
        saved = self.course_repository.create(entity)
        result = CourseBoundaries.output_boundary(saved)
        return result