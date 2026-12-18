from dataclasses import dataclass
from typing import Optional


@dataclass
class ApplicantDataInterface:
    id: Optional[int] = None
    user_id: Optional[int] = None
    name: Optional[str] = None
    email: Optional[str] = None
    mobile: Optional[str] = None
    cnic: Optional[str] = None
    province: Optional[str] = None
    gender: Optional[str] = None
    is_person_with_disability: Optional[bool] = None
    segment: Optional[str] = None
    heard_about: Optional[str] = None
    application_status: Optional[str] = None
    course_id: Optional[int] = None
    rejection_reason: Optional[str] = None