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
    "REGISTERED",
    "ELIGIBLE",
    "NOT_ELIGIBLE",
    "ASSESSED",
    "PLACED",
    "ENROLLED",
    "WAITLISTED",
})


class ApplicantEntity:

    def __init__(
        self,
        id: Optional[int],
        user_id: int,
        cnic: str,
        province: str,
        gender: str,
        is_person_with_disability: bool,
        segment: str,
        heard_about: str,
        application_status: Optional[str] = "REGISTERED",
    ):
        self.id = id
        self.user_id = user_id
        self.cnic = cnic
        self.province = province
        self.gender = gender
        self.is_person_with_disability = is_person_with_disability
        self.segment = segment
        self.heard_about = heard_about
        self.application_status = application_status

    # ID
    def get_id(self) -> Optional[int]:
        return self._id
    
    def set_id(self, value: Optional[int]) -> None:
    
        if value is not None and (
            isinstance(value, bool) or not isinstance(value, int)
        ):
            error = ApplicantErrorList.APPLICANT_ID_INVALID_TYPE
    
        elif value is not None and value <= 0:
            error = ApplicantErrorList.APPLICANT_ID_INVALID
    
        else:
            self._id = value
            return
    
        ValidationError.raise_error(error)
    
    id = property(get_id, set_id)
    
    
    # USER ID
    def get_user_id(self) -> Optional[int]:
        return self._user_id
    
    def set_user_id(self, value: Optional[int]) -> None:
    
        if value is None:
            error = ApplicantErrorList.USER_ID_REQUIRED
    
        elif isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            error = ApplicantErrorList.INVALID_USER_ID
    
        else:
            self._user_id = value
            return
    
        ValidationError.raise_error(error)
    
    user_id = property(get_user_id, set_user_id)

    # CNIC
    def get_cnic(self) -> Optional[str]:
        return self._cnic

    def set_cnic(self, value: str) -> None:
        if value is None or not isinstance(value, str):
            ValidationError.raise_error(ApplicantErrorList.CNIC_REQUIRED)

        value = "".join(character for character in value if character.isdigit())

        if len(value) != 13:
            ValidationError.raise_error(ApplicantErrorList.INVALID_CNIC)

        self._cnic = value

    cnic = property(get_cnic, set_cnic)

    # PROVINCE
    def get_province(self) -> Optional[str]:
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

    # GENDER
    def get_gender(self) -> Optional[str]:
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

    # DISABILITY
    def get_is_person_with_disability(self) -> Optional[str]:
        return self._is_person_with_disability

    def set_is_person_with_disability(self, value: Optional[str]) -> None:
        if value is not None and not isinstance(value, str):
            ValidationError.raise_error(
                ApplicantErrorList.INVALID_DISABILITY_DECLARATION
            )

        if value is not None:
            value = value.strip().lower()

            if value not in ("yes", "no"):
                ValidationError.raise_error(
                    ApplicantErrorList.INVALID_DISABILITY_DECLARATION
                )

        self._is_person_with_disability = value

    is_person_with_disability = property(
        get_is_person_with_disability,
        set_is_person_with_disability,
    )

    # SEGMENT
    def get_segment(self) -> Optional[str]:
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

    # HEARD ABOUT
    def get_heard_about(self) -> Optional[str]:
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

    # APPLICATION STATUS
    def get_application_status(self) -> Optional[str]:
        return self._application_status

    def set_application_status(self, value: Optional[str]) -> None:
        if value is None:
            self._application_status = "REGISTERED"
            return

        if not isinstance(value, str):
            ValidationError.raise_error(
                ApplicantErrorList.INVALID_APPLICATION_STATUS
            )

        value = value.strip().upper()

        if value not in ALLOWED_APPLICATION_STATUSES:
            ValidationError.raise_error(
                ApplicantErrorList.INVALID_APPLICATION_STATUS
            )

        self._application_status = value

    application_status = property(
        get_application_status,
        set_application_status,
    )