from user_authentication.domain.application.interfaces.token_data import TokenDataInterface
from user_authentication.domain.application.usecases.boundaries.token_boundaries import TokenBoundaries


class GenerateTokenUseCase:

    def __init__(self, authentication_repository):
        self.authentication_repository = authentication_repository

    def generate_tokens(self, user_id: int) -> TokenDataInterface:
        tokens = self.authentication_repository.generate_tokens(user_id)
        return TokenBoundaries.output_boundary(tokens)