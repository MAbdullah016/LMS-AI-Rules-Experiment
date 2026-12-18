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


class RejectApplicationUseCase:

    def __init__(self, applicant_repository):
        self.applicant_repository = applicant_repository

    def reject_application(
        self,
        applicant_id: int,
        reason: str,
    ) -> ApplicantDataInterface:
        if reason is None or not str(reason).strip():
            ValidationError.raise_error(ApplicantErrorList.REJECTION_REASON_REQUIRED)

        existing = self.applicant_repository.get_by_id(applicant_id)

        if existing is None:
            ValidationError.raise_error(ApplicantErrorList.APPLICANT_NOT_FOUND)

        if existing.application_status != "PENDING":
            ValidationError.raise_error(ApplicantErrorList.APPLICATION_NOT_PENDING)

        existing.application_status = "REJECTED"
        existing.rejection_reason = str(reason).strip()
        updated = self.applicant_repository.update(existing)
        return ApplicantBoundaries.output_boundary(updated)