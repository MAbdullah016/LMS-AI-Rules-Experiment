from typing import Optional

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
from common.pagination.pagination import PaginatedQuery, PaginatedResult


class GetApplicantUseCase:

    def __init__(self, applicant_repository):
        self.applicant_repository = applicant_repository

    def get_applicant(self, applicant_id: Optional[int]) -> ApplicantDataInterface:
        if not isinstance(applicant_id, int) or isinstance(applicant_id, bool):
            ValidationError.raise_error(
                ApplicantErrorList.APPLICANT_ID_INVALID_TYPE
            )

        if applicant_id <= 0:
            ValidationError.raise_error(ApplicantErrorList.APPLICANT_NOT_FOUND)

        applicant = self.applicant_repository.get_by_id(applicant_id)

        if applicant is None:
            ValidationError.raise_error(ApplicantErrorList.APPLICANT_NOT_FOUND)

        result = ApplicantBoundaries.output_boundary(applicant)
        return result

    def get_applicant_by_user_id(self, user_id: Optional[int]) -> ApplicantDataInterface:
        if not isinstance(user_id, int) or isinstance(user_id, bool):
            ValidationError.raise_error(ApplicantErrorList.INVALID_USER_ID)

        if user_id <= 0:
            ValidationError.raise_error(ApplicantErrorList.APPLICANT_NOT_FOUND)

        applicant = self.applicant_repository.get_by_user_id(user_id)

        if applicant is None:
            ValidationError.raise_error(ApplicantErrorList.APPLICANT_NOT_FOUND)

        result = ApplicantBoundaries.output_boundary(applicant)
        return result   

    @staticmethod
    def _normalize_status_filter(raw: Optional[str]) -> Optional[str]:
        if raw is None or str(raw).strip() == "":
            return None

        normalized = str(raw).strip().lower()
        mapping = {
            "pending": "PENDING",
            "approved": "APPROVED",
            "rejected": "REJECTED",
        }

        if normalized not in mapping:
            ValidationError.raise_error(
                ApplicantErrorList.INVALID_APPLICATION_STATUS_FILTER,
            )

        return mapping[normalized]

    def get_applicants_page(
        self,
        limit: int,
        offset: int,
        application_status: Optional[str] = None,
    ) -> PaginatedResult[ApplicantDataInterface]:

        status_filter = self._normalize_status_filter(application_status)

        def fetch_page(**kwargs):
            return self.applicant_repository.get_paginated_applicants(
                limit=kwargs["limit"],
                offset=kwargs["offset"],
                application_status=status_filter,
            )

        return PaginatedQuery.paginated_query(
            fetch_page=fetch_page,
            limit=limit,
            offset=offset,
            output_boundary=ApplicantBoundaries.output_list_boundary,
        )