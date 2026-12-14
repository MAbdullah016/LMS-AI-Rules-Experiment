
from registration.domain.application.usecases.boundaries.registration_boundaries import RegistrationBoundaries
from registration.domain.application.interfaces.registration_data import RegistrationDataInterface


class RegisterApplicantUseCase:

    def __init__(self, registration_repository):
        self.registration_repository = registration_repository

    def register_applicant(self,registration_data: RegistrationDataInterface):

        registration = RegistrationBoundaries.input_boundary(registration_data)

        result = self.registration_repository.register_applicant(registration)
        return RegistrationBoundaries.output_boundary(result)
