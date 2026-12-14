from dataclasses import dataclass
from typing import Optional


@dataclass
class ApplicantDataInterface:
    id: Optional[int] = None
    user_id: Optional[int] = None
    cnic: Optional[str] = None
    province: Optional[str] = None
    gender: Optional[str] = None
    is_person_with_disability: Optional[str] = None
    segment: Optional[str] = None
    heard_about: Optional[str] = None
    application_status: Optional[str] = None