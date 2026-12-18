from typing import Optional

from common.exceptions.validation_error import ValidationError
from courses.infrastructure.error_list.course_error_list import CourseErrorList

ALLOWED_STATUSES = frozenset({"draft", "published", "archived"})


class CourseEntity:

    def __init__(
        self,
        id: Optional[int],
        title: str,
        vendor_name: str,
        passing_grade_label: str,
        sort_order: int = 0,
        status: str = "draft",
        vue_exam_number: Optional[str] = None,
        description: Optional[str] = None,
        slug: Optional[str] = None,
    ):
        self.id = id
        self.title = title
        self.vendor_name = vendor_name
        self.passing_grade_label = passing_grade_label
        self.sort_order = sort_order
        self.status = status
        self.vue_exam_number = vue_exam_number
        self.description = description
        self.slug = slug

    def get_id(self) -> Optional[int]:
        return self._id

    def set_id(self, value: Optional[int]) -> None:
        if value is not None and (
            isinstance(value, bool) or not isinstance(value, int)
        ):
            ValidationError.raise_error(CourseErrorList.COURSE_ID_INVALID_TYPE)
        self._id = value

    id = property(get_id, set_id)

    def get_title(self) -> str:
        return self._title

    def set_title(self, value: str) -> None:
        if not value or not isinstance(value, str) or not value.strip():
            ValidationError.raise_error(CourseErrorList.TITLE_REQUIRED)
        self._title = value.strip()

    title = property(get_title, set_title)

    def get_vendor_name(self) -> str:
        return self._vendor_name

    def set_vendor_name(self, value: str) -> None:
        if not value or not isinstance(value, str) or not value.strip():
            ValidationError.raise_error(CourseErrorList.VENDOR_NAME_REQUIRED)
        self._vendor_name = value.strip()

    vendor_name = property(get_vendor_name, set_vendor_name)

    def get_passing_grade_label(self) -> str:
        return self._passing_grade_label

    def set_passing_grade_label(self, value: str) -> None:
        self._passing_grade_label = (value or "").strip()

    passing_grade_label = property(get_passing_grade_label, set_passing_grade_label)

    def get_sort_order(self) -> int:
        return self._sort_order

    def set_sort_order(self, value: int) -> None:
        if value is None:
            self._sort_order = 0
            return
        if isinstance(value, bool) or not isinstance(value, int):
            ValidationError.raise_error(CourseErrorList.SORT_ORDER_INVALID_TYPE)
        self._sort_order = value

    sort_order = property(get_sort_order, set_sort_order)

    def get_status(self) -> str:
        return self._status

    def set_status(self, value: str) -> None:
        if value not in ALLOWED_STATUSES:
            ValidationError.raise_error(CourseErrorList.INVALID_STATUS)
        self._status = value

    status = property(get_status, set_status)

    def get_vue_exam_number(self) -> Optional[str]:
        return self._vue_exam_number

    def set_vue_exam_number(self, value: Optional[str]) -> None:
        self._vue_exam_number = value.strip() if value else None

    vue_exam_number = property(get_vue_exam_number, set_vue_exam_number)

    def get_description(self) -> Optional[str]:
        return self._description

    def set_description(self, value: Optional[str]) -> None:
        self._description = value.strip() if value else None

    description = property(get_description, set_description)

    def get_slug(self) -> Optional[str]:
        return self._slug

    def set_slug(self, value: Optional[str]) -> None:
        self._slug = value.strip() if value else None

    slug = property(get_slug, set_slug)