from typing import Optional

from common.pagination.pagination import PaginatedEntityPage, PaginatedRepository
from applicants.domain.entities.applicant import ApplicantEntity
from applicants.models.applicant import Applicant as ApplicantModel
from applicants.operations.applicant import ApplicantOperations


def _to_entity(model: ApplicantModel) -> ApplicantEntity:
    return ApplicantEntity(
        id=model.id,
        user_id=model.user_id,
        name=model.name,
        email=model.email,
        mobile=model.mobile,
        cnic=model.cnic,
        province=model.province,
        gender=model.gender,
        is_person_with_disability=model.is_person_with_disability,
        segment=model.segment,
        heard_about=model.heard_about,
        application_status=model.application_status,
        course_id=model.course_id,
        rejection_reason=model.rejection_reason,
    )


class DjangoApplicantRepository:

    def create(self, applicant: ApplicantEntity) -> ApplicantEntity:
        model = ApplicantOperations.create_applicant(applicant)
        return _to_entity(model)

    def update(self, applicant: ApplicantEntity) -> ApplicantEntity:
        model = ApplicantOperations.update_applicant(applicant)
        return _to_entity(model)

    def get_by_id(self, applicant_id: int) -> Optional[ApplicantEntity]:
        try:
            return _to_entity(
                ApplicantOperations.get_applicant_by_id(applicant_id)
            )
        except ApplicantModel.DoesNotExist:
            return None

    def get_by_user_id(self, user_id: int) -> Optional[ApplicantEntity]:
        try:
            return _to_entity(
                ApplicantOperations.get_applicant_by_user_id(user_id)
            )
        except ApplicantModel.DoesNotExist:
            return None

    def get_by_cnic(self, cnic: str) -> Optional[ApplicantEntity]:
        try:
            return _to_entity(
                ApplicantOperations.get_applicant_by_cnic(cnic)
            )
        except ApplicantModel.DoesNotExist:
            return None

    def get_by_email(self, email: str) -> Optional[ApplicantEntity]:
        if not (email or "").strip():
            return None

        try:
            return _to_entity(
                ApplicantOperations.get_applicant_by_email(email)
            )
        except ApplicantModel.DoesNotExist:
            return None

    def get_by_mobile(self, mobile: str) -> Optional[ApplicantEntity]:
        if not (mobile or "").strip():
            return None

        try:
            return _to_entity(
                ApplicantOperations.get_applicant_by_mobile(mobile)
            )
        except ApplicantModel.DoesNotExist:
            return None

    def get_paginated_applicants(
        self,
        limit: int,
        offset: int,
        application_status: Optional[str] = None,
    ) -> PaginatedEntityPage[ApplicantEntity]:
        def fetch_page(page_limit, page_offset):
            return ApplicantOperations.list_applicants_paginated(
                page_limit,
                page_offset,
                application_status=application_status,
            )

        return PaginatedRepository.execute(
            fetch_page=fetch_page,
            to_entity=_to_entity,
            limit=limit,
            offset=offset,
        )