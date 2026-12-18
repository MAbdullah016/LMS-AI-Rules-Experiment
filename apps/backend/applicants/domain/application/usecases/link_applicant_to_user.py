from applicants.domain.application.interfaces.applicant_data import (
    ApplicantDataInterface,
)
from applicants.domain.application.usecases.boundaries.applicant_boundaries import (
    ApplicantBoundaries,
)
from applicants.infrastructure.error_list.applicant_error_list import (
    ApplicantErrorList,
)
from common.exceptions.validation_error import ValidationError
from users.domain.application.usecases.get_user import GetUserUseCase


class LinkApplicantToUserUseCase:

    def __init__(self, applicant_repository, user_repository):
        self.applicant_repository = applicant_repository
        self.user_repository = user_repository

    def link_applicant_to_user(
        self,
        applicant_id: int,
        user_id: int,
    ) -> ApplicantDataInterface:
        if not isinstance(applicant_id, int) or isinstance(applicant_id, bool):
            ValidationError.raise_error(ApplicantErrorList.APPLICANT_NOT_FOUND)

        if not isinstance(user_id, int) or isinstance(user_id, bool):
            ValidationError.raise_error(ApplicantErrorList.INVALID_USER_ID)

        existing = self.applicant_repository.get_by_id(applicant_id)

        if existing is None:
            ValidationError.raise_error(ApplicantErrorList.APPLICANT_NOT_FOUND)

        if existing.application_status != "APPROVED":
            ValidationError.raise_error(ApplicantErrorList.APPLICATION_NOT_APPROVED)

        if existing.user_id is not None:
            ValidationError.raise_error(ApplicantErrorList.APPLICANT_ALREADY_LINKED)

        GetUserUseCase(self.user_repository).get_user(user_id)

        existing.user_id = user_id
        updated = self.applicant_repository.update(existing)
        return ApplicantBoundaries.output_boundary(updated)