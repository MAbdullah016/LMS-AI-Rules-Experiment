from registration.domain.entities.registration import RegistrationEntity
from registration.operations.registration import RegistrationOperations

class DjangoRegistrationRepository:

    def register_applicant(self, registration: RegistrationEntity) -> RegistrationEntity:

        result = RegistrationOperations.register_applicant(registration)

        return result