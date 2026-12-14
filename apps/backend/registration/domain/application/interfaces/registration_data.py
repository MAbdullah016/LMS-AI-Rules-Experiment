from dataclasses import dataclass
from typing import Optional


@dataclass
class RegistrationDataInterface:
    full_name: Optional[str] = None
    email: Optional[str] = None
    mobile: Optional[str] = None
    cnic: Optional[str] = None
    province: Optional[str] = None
    gender: Optional[str] = None
    is_person_with_disability: Optional[str] = None
    segment: Optional[str] = None
    heard_about: Optional[str] = None
    user_id: Optional[int] = None
    applicant_id: Optional[int] = None
    application_status: Optional[str] = None
