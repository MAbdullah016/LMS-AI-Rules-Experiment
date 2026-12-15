from registration.domain.entities.registration import RegistrationEntity


class MemoryRegistrationRepository:

    def __init__(self):
        self.registrations = []

    def register_applicant(self, registration: RegistrationEntity) -> RegistrationEntity:

        self.registrations.append(registration)

        return registration