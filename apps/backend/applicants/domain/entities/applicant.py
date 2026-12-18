import re
from typing import Optional

from common.exceptions.validation_error import ValidationError
from applicants.infrastructure.error_list.applicant_error_list import (
    ApplicantErrorList,
)

ALLOWED_PROVINCES = frozenset({
    "punjab",
    "sindh",
    "kp",
    "balochistan",
    "gb",
    "ajk",
    "ict",
})

ALLOWED_GENDERS = frozenset({
    "female",
    "male",
    "other",
    "na",
})

ALLOWED_SEGMENTS = frozenset({
    "student",
    "fresh-graduate",
    "freelancer",
    "government",
    "other",
})

ALLOWED_HEARD_ABOUT = frozenset({
    "social",
    "friend",
    "institution",
    "message",
    "other",
})

ALLOWED_APPLICATION_STATUSES = frozenset({
    "PENDING",
    "APPROVED",
    "REJECTED",
    "REGISTERED",
    "ELIGIBLE",
    "NOT_ELIGIBLE",
    "ASSESSED",
    "PLACED",
    "ENROLLED",
    "WAITLISTED",
})

MAX_REJECTION_REASON_LENGTH = 2000

PK_MOBILE_PATTERN = re.compile(r"^03\d{2}-\d{7}$")


def disability_wire_value_to_bool(value: str) -> bool:
    if value is None:
        return False

    return value.strip().lower() == "yes"


class ApplicantEntity:

    def __init__(
        self,
        id: Optional[int],
        user_id: Optional[int],
        cnic: str,
        province: str,
        gender: str,
        is_person_with_disability: bool,
        segment: str,
        heard_about: str,
        name: str = "",
        email: str = "",
        mobile: str = "",
        application_status: str = "REGISTERED",
        course_id: Optional[int] = None,
        rejection_reason: Optional[str] = None,
    ):
        self.id = id
        self.user_id = user_id
        self.course_id = course_id
        self.rejection_reason = rejection_reason
        self.name = name
        self.email = email
        self.mobile = mobile
        self.cnic = cnic
        self.province = province
        self.gender = gender
        self.is_person_with_disability = is_person_with_disability
        self.segment = segment
        self.heard_about = heard_about
        self.application_status = application_status

    def get_id(self) -> Optional[int]:
        return self._id

    def set_id(self, value: Optional[int]) -> None:
        if value is not None and (
            isinstance(value, bool) or not isinstance(value, int)
        ):
            ValidationError.raise_error(
                ApplicantErrorList.APPLICANT_ID_INVALID_TYPE
            )

        self._id = value

    id = property(get_id, set_id)

    def get_user_id(self) -> Optional[int]:
        return self._user_id

    def set_user_id(self, value) -> None:
        if value is None:
            self._user_id = None
            return

        if isinstance(value, bool) or not isinstance(value, int):
            ValidationError.raise_error(ApplicantErrorList.INVALID_USER_ID)

        if value <= 0:
            ValidationError.raise_error(ApplicantErrorList.INVALID_USER_ID)

        self._user_id = value

    user_id = property(get_user_id, set_user_id)

    def get_name(self) -> str:
        return self._name

    def set_name(self, value: str) -> None:
        if value is None or not isinstance(value, str):
            ValidationError.raise_error(ApplicantErrorList.NAME_REQUIRED)

        value = value.strip()

        if not value:
            ValidationError.raise_error(ApplicantErrorList.NAME_REQUIRED)

        self._name = value

    name = property(get_name, set_name)

    def get_email(self) -> str:
        return self._email

    def set_email(self, value: str) -> None:
        if value is None or not isinstance(value, str):
            ValidationError.raise_error(ApplicantErrorList.EMAIL_REQUIRED)

        value = value.strip().lower()

        if not value:
            ValidationError.raise_error(ApplicantErrorList.EMAIL_REQUIRED)

        if "@" not in value or value.startswith("@") or value.endswith("@"):
            ValidationError.raise_error(ApplicantErrorList.INVALID_EMAIL)

        local_part, _, domain = value.partition("@")

        if not local_part or not domain or "." not in domain:
            ValidationError.raise_error(ApplicantErrorList.INVALID_EMAIL)

        self._email = value

    email = property(get_email, set_email)

    def get_mobile(self) -> str:
        return self._mobile

    def set_mobile(self, value: str) -> None:
        if value is None:
            value = ""

        if not isinstance(value, str):
            ValidationError.raise_error(ApplicantErrorList.INVALID_MOBILE)

        value = value.strip()

        if not value:
            self._mobile = ""
            return

        if not PK_MOBILE_PATTERN.fullmatch(value):
            ValidationError.raise_error(ApplicantErrorList.INVALID_MOBILE)

        self._mobile = value

    mobile = property(get_mobile, set_mobile)

    def get_application_status(self) -> str:
        return self._application_status

    def set_application_status(self, value: str) -> None:
        if value is None or not isinstance(value, str):
            ValidationError.raise_error(ApplicantErrorList.INVALID_APPLICATION_STATUS)

        value = value.strip().upper()

        if value not in ALLOWED_APPLICATION_STATUSES:
            ValidationError.raise_error(ApplicantErrorList.INVALID_APPLICATION_STATUS)

        self._application_status = value

    application_status = property(get_application_status, set_application_status)

    def get_cnic(self) -> str:
        return self._cnic

    def set_cnic(self, value: str) -> None:
        if value is None or not isinstance(value, str):
            ValidationError.raise_error(ApplicantErrorList.CNIC_REQUIRED)

        value = "".join(character for character in value if character.isdigit())

        if len(value) != 13:
            ValidationError.raise_error(ApplicantErrorList.INVALID_CNIC)

        self._cnic = value

    cnic = property(get_cnic, set_cnic)

    def get_province(self) -> str:
        return self._province

    def set_province(self, value: str) -> None:
        if value is None or not isinstance(value, str):
            ValidationError.raise_error(ApplicantErrorList.PROVINCE_REQUIRED)

        value = value.strip().lower()

        if not value:
            ValidationError.raise_error(ApplicantErrorList.PROVINCE_REQUIRED)

        if value not in ALLOWED_PROVINCES:
            ValidationError.raise_error(ApplicantErrorList.INVALID_PROVINCE)

        self._province = value

    province = property(get_province, set_province)

    def get_gender(self) -> str:
        return self._gender

    def set_gender(self, value: str) -> None:
        if value is None or not isinstance(value, str):
            ValidationError.raise_error(ApplicantErrorList.GENDER_REQUIRED)

        value = value.strip().lower()

        if not value:
            ValidationError.raise_error(ApplicantErrorList.GENDER_REQUIRED)

        if value not in ALLOWED_GENDERS:
            ValidationError.raise_error(ApplicantErrorList.INVALID_GENDER)

        self._gender = value

    gender = property(get_gender, set_gender)

    def get_is_person_with_disability(self) -> bool:
        return self._is_person_with_disability

    def set_is_person_with_disability(self, value) -> None:
        if value is None:
            ValidationError.raise_error(
                ApplicantErrorList.INVALID_DISABILITY_DECLARATION
            )

        if not isinstance(value, bool):
            ValidationError.raise_error(
                ApplicantErrorList.INVALID_DISABILITY_DECLARATION
            )

        self._is_person_with_disability = value

    is_person_with_disability = property(
        get_is_person_with_disability,
        set_is_person_with_disability,
    )

    def get_segment(self) -> str:
        return self._segment

    def set_segment(self, value: str) -> None:
        if value is None or not isinstance(value, str):
            ValidationError.raise_error(ApplicantErrorList.SEGMENT_REQUIRED)

        value = value.strip().lower()

        if not value:
            ValidationError.raise_error(ApplicantErrorList.SEGMENT_REQUIRED)

        if value not in ALLOWED_SEGMENTS:
            ValidationError.raise_error(ApplicantErrorList.INVALID_SEGMENT)

        self._segment = value

    segment = property(get_segment, set_segment)

    def get_heard_about(self) -> str:
        return self._heard_about

    def set_heard_about(self, value: str) -> None:
        if value is None or not isinstance(value, str):
            ValidationError.raise_error(ApplicantErrorList.HEARD_ABOUT_REQUIRED)

        value = value.strip().lower()

        if not value:
            ValidationError.raise_error(ApplicantErrorList.HEARD_ABOUT_REQUIRED)

        if value not in ALLOWED_HEARD_ABOUT:
            ValidationError.raise_error(ApplicantErrorList.INVALID_HEARD_ABOUT)

        self._heard_about = value

    heard_about = property(get_heard_about, set_heard_about)

    def get_course_id(self) -> Optional[int]:
        return self._course_id

    def set_course_id(self, value: Optional[int]) -> None:
        if value is None:
            self._course_id = None
            return

        if isinstance(value, bool) or not isinstance(value, int):
            ValidationError.raise_error(ApplicantErrorList.INVALID_COURSE_ID)

        if value <= 0:
            ValidationError.raise_error(ApplicantErrorList.INVALID_COURSE_ID)

        self._course_id = value

    course_id = property(get_course_id, set_course_id)

    def get_rejection_reason(self) -> Optional[str]:
        return self._rejection_reason

    def set_rejection_reason(self, value: Optional[str]) -> None:
        if value is None or value == "":
            self._rejection_reason = None
            return

        if not isinstance(value, str):
            ValidationError.raise_error(ApplicantErrorList.INVALID_REJECTION_REASON)

        value = value.strip()

        if not value:
            self._rejection_reason = None
            return

        if len(value) > MAX_REJECTION_REASON_LENGTH:
            ValidationError.raise_error(ApplicantErrorList.INVALID_REJECTION_REASON)

        self._rejection_reason = value

    rejection_reason = property(get_rejection_reason, set_rejection_reason)