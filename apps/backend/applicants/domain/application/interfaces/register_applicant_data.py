from dataclasses import dataclass
from typing import Optional


@dataclass
class RegisterApplicantDataInterface:
    name: Optional[str] = None
    cnic: Optional[str] = None
    email: Optional[str] = None
    mobile: Optional[str] = None
    province: Optional[str] = None
    gender: Optional[str] = None
    disability: Optional[str] = None
    segment: Optional[str] = None
    heard_about: Optional[str] = None
    course_id: Optional[int] = None


@dataclass
class RegisterApplicantResultDataInterface:
    applicant_id: int
    status: str
    course_id: Optional[int] = None