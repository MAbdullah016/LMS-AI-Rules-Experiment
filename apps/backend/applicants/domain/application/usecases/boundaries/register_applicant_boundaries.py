from applicants.domain.application.interfaces.register_applicant_data import (
    RegisterApplicantDataInterface,
    RegisterApplicantResultDataInterface,
)
from applicants.domain.entities.applicant import (
    ApplicantEntity,
    disability_wire_value_to_bool,
)


class RegisterApplicantBoundaries:

    @classmethod
    def input_boundary(
        cls,
        data: RegisterApplicantDataInterface,
    ) -> ApplicantEntity:
        return ApplicantEntity(
            id=None,
            user_id=None,
            name=data.name or "",
            email=data.email or "",
            mobile=(data.mobile or "").strip(),
            cnic=data.cnic or "",
            province=data.province or "",
            gender=data.gender or "",
            is_person_with_disability=disability_wire_value_to_bool(
                data.disability or "",
            ),
            segment=data.segment or "",
            heard_about=data.heard_about or "",
            application_status="PENDING",
            course_id=data.course_id,
        )

    @classmethod
    def output_boundary(
        cls,
        entity: ApplicantEntity,
    ) -> RegisterApplicantResultDataInterface:
        return RegisterApplicantResultDataInterface(
            applicant_id=entity.id,
            status=entity.application_status,
            course_id=entity.course_id,
        )