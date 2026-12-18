from applicants.domain.application.interfaces.applicant_data import (
    ApplicantDataInterface,
)
from applicants.domain.entities.applicant import ApplicantEntity


class ApplicantBoundaries:

    @classmethod
    def input_boundary(cls, data: ApplicantDataInterface) -> ApplicantEntity:
        return ApplicantEntity(
            id=data.id,
            user_id=data.user_id,
            name=data.name or "",
            email=data.email or "",
            mobile=(data.mobile or "").strip(),
            cnic=data.cnic or "",
            province=data.province or "",
            gender=data.gender or "",
            is_person_with_disability=(
                data.is_person_with_disability
                if data.is_person_with_disability is not None
                else None
            ),
            segment=data.segment or "",
            heard_about=data.heard_about or "",
            application_status=data.application_status or "REGISTERED",
            course_id=data.course_id,
            rejection_reason=data.rejection_reason,
        )

    @classmethod
    def output_boundary(cls, entity: ApplicantEntity) -> ApplicantDataInterface:
        return ApplicantDataInterface(
            id=entity.id,
            user_id=entity.user_id,
            name=entity.name,
            email=entity.email,
            mobile=entity.mobile,
            cnic=entity.cnic,
            province=entity.province,
            gender=entity.gender,
            is_person_with_disability=entity.is_person_with_disability,
            segment=entity.segment,
            heard_about=entity.heard_about,
            application_status=entity.application_status,
            course_id=entity.course_id,
            rejection_reason=entity.rejection_reason,
        )

    @classmethod
    def output_list_boundary(
        cls,
        entities: list[ApplicantEntity],
    ) -> list[ApplicantDataInterface]:
        return [cls.output_boundary(entity) for entity in entities]