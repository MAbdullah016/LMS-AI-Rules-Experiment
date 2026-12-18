from courses.domain.entities.course import CourseEntity
from courses.models.course import Course as CourseModel


def _entity_to_model_defaults(course: CourseEntity) -> dict:
    return {
        "title": course.title,
        "vendor_name": course.vendor_name,
        "vue_exam_number": course.vue_exam_number,
        "passing_grade_label": course.passing_grade_label,
        "description": course.description,
        "sort_order": course.sort_order,
        "status": course.status,
        "slug": course.slug,
    }


class CourseOperations:

    @staticmethod
    def create_course(course: CourseEntity) -> CourseModel:
        return CourseModel.objects.create(**_entity_to_model_defaults(course))

    @staticmethod
    def get_course_by_id(course_id: int) -> CourseModel:
        return CourseModel.objects.get(pk=course_id)

    @staticmethod
    def list_published_paginated(limit: int, offset: int):
        queryset = (
            CourseModel.objects.filter(status=CourseModel.Status.PUBLISHED)
            .order_by("sort_order", "id")
        )
        total = queryset.count()
        models = list(queryset[offset : offset + limit])
        return models, total

    @staticmethod
    def list_all_paginated(limit: int, offset: int):
        queryset = CourseModel.objects.order_by("sort_order", "id")
        total = queryset.count()
        models = list(queryset[offset : offset + limit])
        return models, total

    @staticmethod
    def update_course(course: CourseEntity) -> CourseModel:
        model = CourseModel.objects.get(pk=course.id)
        for field, value in _entity_to_model_defaults(course).items():
            setattr(model, field, value)
        model.save()
        return model