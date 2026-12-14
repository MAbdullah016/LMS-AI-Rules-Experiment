from typing import Optional
 
from applicants.domain.application.interfaces.applicant_data import ApplicantDataInterface
from applicants.domain.application.usecases.boundaries.applicant_boundaries import ApplicantBoundaries
from applicants.infrastructure.error_list.applicant_error_list import ApplicantErrorList
from common.exceptions.validation_error import ValidationError
from common.pagination.pagination import PaginatedQuery, PaginatedResult
 
 
class GetApplicantUseCase:
 
    def __init__(self, applicant_repository):
        self.applicant_repository = applicant_repository
 
    def get_applicant(self, applicant_id: Optional[int]) -> ApplicantDataInterface:
 
        applicant = self.applicant_repository.get_by_id(applicant_id)
 
        if applicant is None:
            ValidationError.raise_error(ApplicantErrorList.APPLICANT_NOT_FOUND)
 
        return ApplicantBoundaries.output_boundary(applicant)
 
    def get_applicant_by_user_id(self, user_id: Optional[int]) -> ApplicantDataInterface:
 
        applicant = self.applicant_repository.get_by_user_id(user_id)
        if applicant is None:
            ValidationError.raise_error(ApplicantErrorList.APPLICANT_NOT_FOUND)
 
        return ApplicantBoundaries.output_boundary(applicant)
    
    def get_applicant_by_cnic(self, cnic: Optional[str]) -> ApplicantDataInterface:

        applicant = self.applicant_repository.get_by_cnic(cnic)
        if applicant is None:
            ValidationError.raise_error(ApplicantErrorList.APPLICANT_NOT_FOUND)

        return ApplicantBoundaries.output_boundary(applicant)
 
    def get_applicants_page(self, limit: int, offset: int) -> PaginatedResult[ApplicantDataInterface]:
 
        return PaginatedQuery.paginated_query(
            fetch_page=self.applicant_repository.get_paginated_applicants,
            limit=limit,
            offset=offset,
            output_boundary=ApplicantBoundaries.output_list_boundary,
        )