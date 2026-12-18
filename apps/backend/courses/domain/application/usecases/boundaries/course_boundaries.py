from courses.domain.application.interfaces.course_data import CourseDataInterface
from courses.domain.entities.course import CourseEntity


class CourseBoundaries:

    @classmethod
    def input_boundary(cls, course_data: CourseDataInterface) -> CourseEntity:
        status = (
            course_data.status
            if course_data.status is not None
            else "draft"
        )
        sort_order = (
            course_data.sort_order
            if course_data.sort_order is not None
            else 0
        )
        return CourseEntity(
            id=course_data.id,
            title=course_data.title or "",
            vendor_name=course_data.vendor_name or "",
            passing_grade_label=(
                course_data.passing_grade_label or ""
            ),
            sort_order=sort_order,
            status=status,
            vue_exam_number=course_data.vue_exam_number,
            description=course_data.description,
            slug=course_data.slug,
        )

    @classmethod
    def output_boundary(cls, course: CourseEntity) -> CourseDataInterface:
        return CourseDataInterface(
            id=course.id,
            title=course.title,
            vendor_name=course.vendor_name,
            vue_exam_number=course.vue_exam_number,
            passing_grade_label=course.passing_grade_label,
            description=course.description,
            sort_order=course.sort_order,
            status=course.status,
            slug=course.slug,
        )

    @classmethod
    def output_list_boundary(
        cls, courses: list[CourseEntity],
    ) -> list[CourseDataInterface]:
        return [cls.output_boundary(course) for course in courses]