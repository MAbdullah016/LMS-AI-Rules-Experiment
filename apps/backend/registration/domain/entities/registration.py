
import re

from common.exceptions.validation_error import ValidationError
from users.infrastructure.error_list.user_error_list import UserErrorList
from applicants.infrastructure.error_list.applicant_error_list import (
    ApplicantErrorList,
)


class RegistrationEntity:

    MAX_NAME_LENGTH = 50
    MAX_EMAIL_LENGTH = 40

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

    def __init__(
        self,
        full_name: str,
        email: str,
        mobile: str,
        cnic: str,
        province: str,
        gender: str,
        is_person_with_disability: str = None,
        segment: str = None,
        heard_about: str = None,
        user_id: int = None,
        applicant_id: int = None,
        application_status: str = "REGISTERED",
    ):
        self.full_name = full_name
        self.email = email
        self.mobile = mobile
        self.cnic = cnic
        self.province = province
        self.gender = gender
        self.is_person_with_disability = is_person_with_disability
        self.segment = segment
        self.heard_about = heard_about
        self.user_id = user_id
        self.applicant_id = applicant_id
        self.application_status = application_status

    # ------------------------------------------------------------------
    # FULL NAME
    # ------------------------------------------------------------------

    def get_full_name(self):
        return self._full_name

    def set_full_name(self, value):
        if value is None or not isinstance(value, str):
            ValidationError.raise_error(UserErrorList.NAME_REQUIRED)

        value = value.strip()

        if not value:
            ValidationError.raise_error(UserErrorList.NAME_REQUIRED)

        if len(value) > self.MAX_NAME_LENGTH:
            ValidationError.raise_error(UserErrorList.NAME_TOO_LONG)

        self._full_name = value

    full_name = property(get_full_name, set_full_name)

    # ------------------------------------------------------------------
    # EMAIL
    # ------------------------------------------------------------------

    def get_email(self):
        return self._email

    def set_email(self, value):
        if value is None:
            ValidationError.raise_error(UserErrorList.EMAIL_REQUIRED)

        if not isinstance(value, str):
            ValidationError.raise_error(
                UserErrorList.INVALID_EMAIL_FORMAT
            )

        value = value.strip().lower()

        if not value:
            ValidationError.raise_error(UserErrorList.EMAIL_REQUIRED)

        if len(value) > self.MAX_EMAIL_LENGTH:
            ValidationError.raise_error(UserErrorList.EMAIL_TOO_LONG)

        if value.count("@") != 1:
            ValidationError.raise_error(
                UserErrorList.INVALID_EMAIL_FORMAT
            )

        local_part, domain = value.split("@")

        if (
            not local_part
            or len(local_part) > 64
            or local_part.startswith(".")
            or local_part.endswith(".")
            or ".." in local_part
        ):
            ValidationError.raise_error(
                UserErrorList.INVALID_EMAIL_FORMAT
            )

        if not re.fullmatch(
            r"[a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]+",
            local_part,
        ):
            ValidationError.raise_error(
                UserErrorList.INVALID_EMAIL_FORMAT
            )

        if (
            not domain
            or "." not in domain
            or domain.startswith(".")
            or domain.endswith(".")
            or ".." in domain
        ):
            ValidationError.raise_error(
                UserErrorList.INVALID_EMAIL_FORMAT
            )

        domain_labels = domain.split(".")

        for label in domain_labels:
            if (
                not label
                or len(label) > 63
                or label.startswith("-")
                or label.endswith("-")
                or not re.fullmatch(r"[a-zA-Z0-9-]+", label)
            ):
                ValidationError.raise_error(
                    UserErrorList.INVALID_EMAIL_FORMAT
                )

        if not any(char.isalpha() for char in domain_labels[0]):
            ValidationError.raise_error(
                UserErrorList.INVALID_EMAIL_FORMAT
            )

        top_level_domain = domain_labels[-1]

        if len(top_level_domain) < 2 or not top_level_domain.isalpha():
            ValidationError.raise_error(
                UserErrorList.INVALID_EMAIL_FORMAT
            )

        self._email = value

    email = property(get_email, set_email)

    # ------------------------------------------------------------------
    # MOBILE
    # ------------------------------------------------------------------

    def get_mobile(self):
        return self._mobile

    def set_mobile(self, value):
        if value is None or not isinstance(value, str):
            ValidationError.raise_error(
                UserErrorList.PHONE_NUMBER_REQUIRED
            )

        value = value.strip()

        if not value:
            ValidationError.raise_error(
                UserErrorList.PHONE_NUMBER_REQUIRED
            )

        normalized = re.sub(r"[\s\-()]", "", value)

        if normalized.startswith("03"):
            normalized = "+92" + normalized[1:]

        elif normalized.startswith("92"):
            normalized = "+" + normalized

        elif normalized.startswith("3"):
            normalized = "+92" + normalized

        if not re.fullmatch(r"\+923\d{9}", normalized):
            ValidationError.raise_error(
                UserErrorList.INVALID_PHONE_NUMBER
            )

        self._mobile = normalized

    mobile = property(get_mobile, set_mobile)

    # ------------------------------------------------------------------
    # CNIC
    # ------------------------------------------------------------------

    def get_cnic(self):
        return self._cnic

    def set_cnic(self, value):
        if value is None or not isinstance(value, str):
            ValidationError.raise_error(
                ApplicantErrorList.CNIC_REQUIRED
            )

        value = "".join(
            character for character in value
            if character.isdigit()
        )

        if len(value) != 13:
            ValidationError.raise_error(
                ApplicantErrorList.INVALID_CNIC
            )

        self._cnic = value

    cnic = property(get_cnic, set_cnic)

    # ------------------------------------------------------------------
    # PROVINCE
    # ------------------------------------------------------------------

    def get_province(self):
        return self._province

    def set_province(self, value):
        if value is None or not isinstance(value, str):
            ValidationError.raise_error(
                ApplicantErrorList.PROVINCE_REQUIRED
            )

        value = value.strip().lower()

        if not value:
            ValidationError.raise_error(
                ApplicantErrorList.PROVINCE_REQUIRED
            )

        if value not in self.ALLOWED_PROVINCES:
            ValidationError.raise_error(
                ApplicantErrorList.INVALID_PROVINCE
            )

        self._province = value

    province = property(get_province, set_province)

    # ------------------------------------------------------------------
    # GENDER
    # ------------------------------------------------------------------

    def get_gender(self):
        return self._gender

    def set_gender(self, value):
        if value is None or not isinstance(value, str):
            ValidationError.raise_error(
                ApplicantErrorList.GENDER_REQUIRED
            )

        value = value.strip().lower()

        if not value:
            ValidationError.raise_error(
                ApplicantErrorList.GENDER_REQUIRED
            )

        if value not in self.ALLOWED_GENDERS:
            ValidationError.raise_error(
                ApplicantErrorList.INVALID_GENDER
            )

        self._gender = value

    gender = property(get_gender, set_gender)

    # ------------------------------------------------------------------
    # DISABILITY
    # ------------------------------------------------------------------

    def get_is_person_with_disability(self):
        return self._is_person_with_disability

    def set_is_person_with_disability(self, value):
        if value is not None and not isinstance(value, str):
            ValidationError.raise_error(
                ApplicantErrorList.INVALID_DISABILITY_DECLARATION
            )

        if value is not None:
            value = value.strip().lower()

            if not value:
                value = None

            elif value not in ("yes", "no"):
                ValidationError.raise_error(
                    ApplicantErrorList.INVALID_DISABILITY_DECLARATION
                )

        self._is_person_with_disability = value

    is_person_with_disability = property(
        get_is_person_with_disability,
        set_is_person_with_disability,
    )

    # ------------------------------------------------------------------
    # SEGMENT
    # ------------------------------------------------------------------

    def get_segment(self):
        return self._segment

    def set_segment(self, value):
        if value is None or not isinstance(value, str):
            ValidationError.raise_error(
                ApplicantErrorList.SEGMENT_REQUIRED
            )

        value = value.strip().lower()

        if not value:
            ValidationError.raise_error(
                ApplicantErrorList.SEGMENT_REQUIRED
            )

        if value not in self.ALLOWED_SEGMENTS:
            ValidationError.raise_error(
                ApplicantErrorList.INVALID_SEGMENT
            )

        self._segment = value

    segment = property(get_segment, set_segment)

    # ------------------------------------------------------------------
    # HEARD ABOUT
    # ------------------------------------------------------------------

    def get_heard_about(self):
        return self._heard_about

    def set_heard_about(self, value):
        if value is None or not isinstance(value, str):
            ValidationError.raise_error(
                ApplicantErrorList.HEARD_ABOUT_REQUIRED
            )

        value = value.strip().lower()

        if not value:
            ValidationError.raise_error(
                ApplicantErrorList.HEARD_ABOUT_REQUIRED
            )

        if value not in self.ALLOWED_HEARD_ABOUT:
            ValidationError.raise_error(
                ApplicantErrorList.INVALID_HEARD_ABOUT
            )

        self._heard_about = value

    heard_about = property(get_heard_about, set_heard_about)

    # ------------------------------------------------------------------
    # USER ID
    # ------------------------------------------------------------------

    def get_user_id(self):
        return self._user_id

    def set_user_id(self, value):
        if value is not None and (
            isinstance(value, bool) or not isinstance(value, int)
        ):
            ValidationError.raise_error(
                ApplicantErrorList.INVALID_USER_ID
            )

        if value is not None and value <= 0:
            ValidationError.raise_error(
                ApplicantErrorList.INVALID_USER_ID
            )

        self._user_id = value

    user_id = property(get_user_id, set_user_id)

    # ------------------------------------------------------------------
    # APPLICANT ID
    # ------------------------------------------------------------------

    def get_applicant_id(self):
        return self._applicant_id

    def set_applicant_id(self, value):
        if value is not None and (
            isinstance(value, bool) or not isinstance(value, int)
        ):
            ValidationError.raise_error(
                ApplicantErrorList.APPLICANT_ID_INVALID_TYPE
            )

        if value is not None and value <= 0:
            ValidationError.raise_error(
                ApplicantErrorList.APPLICANT_ID_INVALID_TYPE
            )

        self._applicant_id = value

    applicant_id = property(get_applicant_id, set_applicant_id)

    # ------------------------------------------------------------------
    # APPLICATION STATUS
    # ------------------------------------------------------------------

    def get_application_status(self):
        return self._application_status

    def set_application_status(self, value):
        if value is None:
            value = "REGISTERED"

        if not isinstance(value, str):
            ValidationError.raise_error(
                ApplicantErrorList.INVALID_APPLICATION_STATUS
            )

        value = value.strip().upper()

        if value not in self.ALLOWED_APPLICATION_STATUSES:
            ValidationError.raise_error(
                ApplicantErrorList.INVALID_APPLICATION_STATUS
            )

        self._application_status = value

    application_status = property(
        get_application_status,
        set_application_status,
    )
