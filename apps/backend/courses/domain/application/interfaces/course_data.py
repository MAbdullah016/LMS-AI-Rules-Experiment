from dataclasses import dataclass
from typing import Optional


@dataclass
class CourseDataInterface:
    id: Optional[int] = None
    title: Optional[str] = None
    vendor_name: Optional[str] = None
    vue_exam_number: Optional[str] = None
    passing_grade_label: Optional[str] = None
    description: Optional[str] = None
    sort_order: Optional[int] = None
    status: Optional[str] = None
    slug: Optional[str] = None