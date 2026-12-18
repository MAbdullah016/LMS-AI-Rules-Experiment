from applicants.domain.application.interfaces.register_applicant_data import (
    RegisterApplicantDataInterface,
    RegisterApplicantResultDataInterface,
)
from applicants.domain.application.usecases.boundaries.register_applicant_boundaries import (
    RegisterApplicantBoundaries,
)
from applicants.infrastructure.error_list.applicant_error_list import (
    ApplicantErrorList,
)
from applicants.infrastructure.exceptions.applicant_conflict_error import (
    ApplicantConflictError,
)
from common.exceptions.validation_error import ValidationError
from courses.domain.application.usecases.get_course import GetCourseUseCase


class RegisterApplicantUseCase:

    def __init__(self, applicant_repository, course_repository):
        self.applicant_repository = applicant_repository
        self.course_repository = course_repository

    def register_applicant(
        self,
        data: RegisterApplicantDataInterface,
    ) -> RegisterApplicantResultDataInterface:

        if data.course_id is None:
            ValidationError.raise_error(ApplicantErrorList.COURSE_ID_REQUIRED)

        GetCourseUseCase(self.course_repository).get_published_course_by_id(
            data.course_id,
        )

        entity = RegisterApplicantBoundaries.input_boundary(data)

        if self.applicant_repository.get_by_cnic(entity.cnic) is not None:
            ApplicantConflictError.raise_conflict(
                "DUPLICATE_CNIC",
                ApplicantErrorList.CNIC_ALREADY_EXISTS,
            )

        if entity.email:
            existing_email = self.applicant_repository.get_by_email(entity.email)
            if existing_email is not None:
                ApplicantConflictError.raise_conflict(
                    "DUPLICATE_EMAIL",
                    ApplicantErrorList.EMAIL_ALREADY_EXISTS,
                )

        if entity.mobile:
            existing_mobile = self.applicant_repository.get_by_mobile(
                entity.mobile,
            )
            if existing_mobile is not None:
                ApplicantConflictError.raise_conflict(
                    "DUPLICATE_MOBILE",
                    ApplicantErrorList.MOBILE_ALREADY_EXISTS,
                )

        saved = self.applicant_repository.create(entity)

        return RegisterApplicantBoundaries.output_boundary(saved)