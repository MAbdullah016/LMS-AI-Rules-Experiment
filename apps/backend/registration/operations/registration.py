from django.db import transaction
from users.domain.entities.user import UserEntity
from users.operations.user import UserOperations
from user_role.models.user_role import UserRole as UserRoleModel

from applicants.domain.entities.applicant import ApplicantEntity
from applicants.operations.applicant import ApplicantOperations

from registration.domain.entities.registration import RegistrationEntity



class RegistrationOperations:

    @staticmethod
    def register_applicant(registration: RegistrationEntity):

        # Get APPLICANT role
        applicant_role = UserRoleModel.objects.get(code="APPLICANT")

        # Create User
        user_entity = UserEntity(
            id=None,
            name=registration.full_name,
            email=registration.email,
            phone_number=registration.mobile,
            role_id=applicant_role.id,
        )

        user_model = UserOperations.create_user(user_entity)

        # Create Applicant
        applicant_entity = ApplicantEntity(
            id=None,
            user_id=user_model.id,
            cnic=registration.cnic,
            province=registration.province,
            gender=registration.gender,
            is_person_with_disability=(
                registration.is_person_with_disability
            ),
            segment=registration.segment,
            heard_about=registration.heard_about,
        )

        applicant_model = ApplicantOperations.create_applicant(applicant_entity)

        # Registration result
        return RegistrationEntity(
            full_name=user_model.name,
            email=user_model.email,
            mobile=user_model.phone_number,
            cnic=applicant_model.cnic,
            province=applicant_model.province,
            gender=applicant_model.gender,
            is_person_with_disability=(
                applicant_model.is_person_with_disability
            ),
            segment=applicant_model.segment,
            heard_about=applicant_model.heard_about,
            user_id=user_model.id,
            applicant_id=applicant_model.id,
            application_status=applicant_model.application_status,
        )