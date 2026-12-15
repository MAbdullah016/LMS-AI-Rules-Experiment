
from registration.domain.application.interfaces.registration_data import (
    RegistrationDataInterface,
)
from registration.domain.entities.registration import RegistrationEntity


class RegistrationBoundaries:

    @staticmethod
    def input_boundary(
        registration_data: RegistrationDataInterface,
    ) -> RegistrationEntity:

        return RegistrationEntity(
            full_name=registration_data.full_name,
            email=registration_data.email,
            mobile=registration_data.mobile,
            cnic=registration_data.cnic,
            province=registration_data.province,
            gender=registration_data.gender,
            is_person_with_disability=(
                registration_data.is_person_with_disability
            ),
            segment=registration_data.segment,
            heard_about=registration_data.heard_about,
        )

    @staticmethod
    def output_boundary(
        registration: RegistrationEntity,
    ) -> RegistrationDataInterface:

        return RegistrationDataInterface(
            full_name=registration.full_name,
            email=registration.email,
            mobile=registration.mobile,
            cnic=registration.cnic,
            province=registration.province,
            gender=registration.gender,
            is_person_with_disability=(
                registration.is_person_with_disability
            ),
            segment=registration.segment,
            heard_about=registration.heard_about,
            application_status=registration.application_status,
        )
