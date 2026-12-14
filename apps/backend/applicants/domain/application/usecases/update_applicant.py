from applicants.domain.application.interfaces.applicant_data import ApplicantDataInterface
from applicants.domain.application.usecases.boundaries.applicant_boundaries import ApplicantBoundaries
from applicants.infrastructure.error_list.applicant_error_list import ApplicantErrorList
from apps.backend.applicants.domain.application.usecases.get_applicant import GetApplicantUseCase
from common.exceptions.validation_error import ValidationError
from users.domain.application.usecases.get_user import GetUserUseCase


class UpdateApplicantUseCase:

    def __init__(self, applicant_repository, user_repository):
        self.applicant_repository = applicant_repository
        self.user_repository = user_repository

    def update_applicant(self, applicant_data: ApplicantDataInterface) -> ApplicantDataInterface:

        entity = ApplicantBoundaries.input_boundary(applicant_data)

        applicant_being_updated = GetApplicantUseCase(self.applicant_repository).get_applicant(entity.id)

        if applicant_being_updated is None:
            ValidationError.raise_error(ApplicantErrorList.APPLICANT_NOT_FOUND)

        GetUserUseCase(self.user_repository).get_user(entity.user_id)

        existing_applicant = GetApplicantUseCase(self.applicant_repository).get_applicant_by_user_id(entity.user_id)

        if existing_applicant is not None and existing_applicant.id != applicant_being_updated.id:
            ValidationError.raise_error(ApplicantErrorList.APPLICANT_ALREADY_EXISTS)

        applicant_with_duplicate_cnic = GetApplicantUseCase(self.applicant_repository).get_applicant_by_cnic(entity.cnic)

        if applicant_with_duplicate_cnic is not None and applicant_with_duplicate_cnic.id != applicant_being_updated.id:
            ValidationError.raise_error(ApplicantErrorList.CNIC_ALREADY_EXISTS)

        updated = self.applicant_repository.update(entity)

        return ApplicantBoundaries.output_boundary(updated)