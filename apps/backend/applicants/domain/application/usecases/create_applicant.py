from applicants.domain.application.interfaces.applicant_data import ApplicantDataInterface
from applicants.domain.application.usecases.boundaries.applicant_boundaries import ApplicantBoundaries
from applicants.infrastructure.error_list.applicant_error_list import ApplicantErrorList
from apps.backend.applicants.domain.application.usecases.get_applicant import GetApplicantUseCase
from common.exceptions.validation_error import ValidationError
from users.domain.application.usecases.get_user import GetUserUseCase


class CreateApplicantUseCase:

    def __init__(self, applicant_repository, user_repository):
        self.applicant_repository = applicant_repository
        self.user_repository = user_repository

    def create_applicant(self, applicant_data: ApplicantDataInterface) -> ApplicantDataInterface:

        entity = ApplicantBoundaries.input_boundary(applicant_data)

        existing_applicant = GetApplicantUseCase(self.applicant_repository).get_applicant_by_user_id(entity.user_id)

        if existing_applicant is not None:
            ValidationError.raise_error(ApplicantErrorList.APPLICANT_ALREADY_EXISTS)
            
        applicant_with_duplicate_cnic = GetApplicantUseCase(self.applicant_repository).get_applicant_by_cnic(entity.cnic) 

        if applicant_with_duplicate_cnic is not None:
            ValidationError.raise_error(ApplicantErrorList.CNIC_ALREADY_EXISTS)

        saved = self.applicant_repository.create(entity)

        return ApplicantBoundaries.output_boundary(saved)