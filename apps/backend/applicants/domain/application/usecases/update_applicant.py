from applicants.domain.application.interfaces.applicant_data import (
    ApplicantDataInterface,
)
from applicants.domain.application.usecases.boundaries.applicant_boundaries import (
    ApplicantBoundaries,
)
from applicants.domain.entities.applicant import PK_MOBILE_PATTERN
from applicants.infrastructure.error_list.applicant_error_list import (
    ApplicantErrorList,
)
from common.exceptions.validation_error import ValidationError
from users.domain.application.usecases.get_user import GetUserUseCase


class UpdateApplicantUseCase:

    def __init__(self, applicant_repository, user_repository):
        self.applicant_repository = applicant_repository
        self.user_repository = user_repository

    def update_applicant(
        self,
        applicant_data: ApplicantDataInterface,
    ) -> ApplicantDataInterface:

        if applicant_data.user_id is None:
            ValidationError.raise_error(ApplicantErrorList.USER_ID_REQUIRED)

        applicant_being_updated = self.applicant_repository.get_by_id(
            applicant_data.id,
        )

        if applicant_being_updated is None:
            ValidationError.raise_error(ApplicantErrorList.APPLICANT_NOT_FOUND)

        incoming_status = applicant_data.application_status
        if (
            incoming_status is not None
            and incoming_status != applicant_being_updated.application_status
        ):
            ValidationError.raise_error(
                ApplicantErrorList.APPLICATION_STATUS_UPDATE_FORBIDDEN,
            )

        incoming_user_id = applicant_data.user_id
        stored_user_id = applicant_being_updated.user_id
        if incoming_user_id != stored_user_id:
            ValidationError.raise_error(
                ApplicantErrorList.USER_LINK_UPDATE_FORBIDDEN,
            )

        user = GetUserUseCase(self.user_repository).get_user(
            applicant_data.user_id,
        )

        mobile = (applicant_data.mobile or "").strip()
        if not mobile:
            phone = (user.phone_number or "").strip()
            if phone and PK_MOBILE_PATTERN.fullmatch(phone):
                mobile = phone

        enriched = ApplicantDataInterface(
            id=applicant_data.id,
            user_id=applicant_data.user_id,
            name=applicant_data.name or user.name or "",
            email=applicant_data.email or user.email or "",
            mobile=mobile,
            cnic=applicant_data.cnic,
            province=applicant_data.province,
            gender=applicant_data.gender,
            is_person_with_disability=applicant_data.is_person_with_disability,
            segment=applicant_data.segment,
            heard_about=applicant_data.heard_about,
            application_status=applicant_being_updated.application_status,
            course_id=applicant_being_updated.course_id,
            rejection_reason=applicant_being_updated.rejection_reason,
        )

        entity = ApplicantBoundaries.input_boundary(enriched)

        applicant_already_linked_to_user = (
            self.applicant_repository.get_by_user_id(entity.user_id)
        )
        if (
            applicant_already_linked_to_user is not None
            and applicant_already_linked_to_user.id != applicant_being_updated.id
        ):
            ValidationError.raise_error(ApplicantErrorList.APPLICANT_ALREADY_EXISTS)

        applicant_with_duplicate_cnic = self.applicant_repository.get_by_cnic(
            entity.cnic,
        )
        if (
            applicant_with_duplicate_cnic is not None
            and applicant_with_duplicate_cnic.id != applicant_being_updated.id
        ):
            ValidationError.raise_error(ApplicantErrorList.CNIC_ALREADY_EXISTS)

        updated = self.applicant_repository.update(entity)

        return ApplicantBoundaries.output_boundary(updated)