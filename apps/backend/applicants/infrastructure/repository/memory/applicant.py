from datetime import datetime, timezone
from typing import Dict, List, Optional

from common.pagination.pagination import PaginatedEntityPage
from applicants.domain.entities.applicant import ApplicantEntity


class InMemoryApplicantRepository:

    def __init__(self):
        self._applicants: Dict[int, ApplicantEntity] = {}
        self._created_at: Dict[int, datetime] = {}
        self._next_id = 1

    def create(self, applicant: ApplicantEntity) -> ApplicantEntity:
        applicant.id = self._next_id
        self._next_id += 1

        self._applicants[applicant.id] = applicant
        self._created_at[applicant.id] = datetime.now(timezone.utc)

        return applicant

    def update(self, applicant: ApplicantEntity) -> ApplicantEntity:
        applicant_being_updated = self._applicants[applicant.id]

        applicant_being_updated.user_id = applicant.user_id
        applicant_being_updated.name = applicant.name
        applicant_being_updated.email = applicant.email
        applicant_being_updated.mobile = applicant.mobile
        applicant_being_updated.cnic = applicant.cnic
        applicant_being_updated.province = applicant.province
        applicant_being_updated.gender = applicant.gender
        applicant_being_updated.is_person_with_disability = (
            applicant.is_person_with_disability
        )
        applicant_being_updated.segment = applicant.segment
        applicant_being_updated.heard_about = applicant.heard_about
        applicant_being_updated.application_status = applicant.application_status
        applicant_being_updated.course_id = applicant.course_id
        applicant_being_updated.rejection_reason = applicant.rejection_reason

        return applicant_being_updated

    def get_by_id(self, applicant_id: int) -> Optional[ApplicantEntity]:
        return self._applicants.get(applicant_id)

    def get_by_user_id(self, user_id: int) -> Optional[ApplicantEntity]:
        for applicant in self._applicants.values():
            if applicant.user_id == user_id:
                return applicant

        return None

    def get_by_cnic(self, cnic: str) -> Optional[ApplicantEntity]:
        for applicant in self._applicants.values():
            if applicant.cnic == cnic:
                return applicant

        return None

    def get_by_email(self, email: str) -> Optional[ApplicantEntity]:
        normalized = (email or "").strip().lower()

        if not normalized:
            return None

        for applicant in self._applicants.values():
            if applicant.email.lower() == normalized:
                return applicant

        return None

    def get_by_mobile(self, mobile: str) -> Optional[ApplicantEntity]:
        normalized = (mobile or "").strip()

        if not normalized:
            return None

        for applicant in self._applicants.values():
            if applicant.mobile == normalized:
                return applicant

        return None

    def _ordered_applicants(self) -> List[ApplicantEntity]:
        applicants = list(self._applicants.values())

        applicants.sort(
            key=lambda item: (
                -self._created_at[item.id].timestamp(),
                item.id,
            )
        )

        return applicants

    def get_paginated_applicants(
        self,
        limit: int,
        offset: int,
        application_status: Optional[str] = None,
    ) -> PaginatedEntityPage[ApplicantEntity]:
        ordered = self._ordered_applicants()
        if application_status is not None:
            ordered = [
                row
                for row in ordered
                if row.application_status == application_status
            ]
        total = len(ordered)
        page = ordered[offset:offset + limit]

        return PaginatedEntityPage(
            items=page,
            total_count=total,
        )

    def clear(self) -> None:
        self._applicants.clear()
        self._created_at.clear()
        self._next_id = 1