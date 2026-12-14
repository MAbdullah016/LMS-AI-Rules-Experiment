from user_authentication.domain.application.interfaces.token_data import TokenDataInterface
from user_authentication.domain.application.usecases.boundaries.token_boundaries import TokenBoundaries
from users.infrastructure.error_list.user_error_list import UserErrorList
from common.exceptions.validation_error import ValidationError


class RefreshAccessTokenUseCase:

    def __init__(self, authentication_repository):
        self.authentication_repository = authentication_repository

    def refresh_access_token(self, refresh_token: str) -> TokenDataInterface:

        if not refresh_token:
            ValidationError.raise_error(UserErrorList.REFRESH_TOKEN_REQUIRED)

        token_data = self.authentication_repository.refresh_access_token(refresh_token)

        if token_data is None:
            ValidationError.raise_error(UserErrorList.INVALID_REFRESH_TOKEN)

        return TokenBoundaries.output_boundary(
            access=token_data["access"],
            expires_in=token_data["expires_in"]
        )