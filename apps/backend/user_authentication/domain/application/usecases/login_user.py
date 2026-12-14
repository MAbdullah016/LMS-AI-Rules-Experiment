from user_authentication.domain.application.interfaces.user_authentication_data import UserAuthenticationDataInterface
from user_authentication.domain.application.interfaces.login_data import LoginDataInterface
from user_authentication.domain.application.usecases.authenticate_user import AuthenticateUserUseCase
from user_authentication.domain.application.usecases.generate_tokens import GenerateTokenUseCase
from user_authentication.domain.application.usecases.boundaries.login_boundaries import LoginBoundaries
from user_role.domain.application.usecases.get_user_role import GetUserRoleUseCase


class LoginUserUseCase:

    def __init__(self, user_repository, authentication_repository, user_role_repository):
        self.user_repository = user_repository
        self.authentication_repository = authentication_repository
        self.user_role_repository = user_role_repository

    def login(self, authentication_data: UserAuthenticationDataInterface) -> LoginDataInterface:

        user = AuthenticateUserUseCase(self.user_repository, self.authentication_repository).authenticate_user(authentication_data)

        role = GetUserRoleUseCase(self.user_role_repository).get_user_role_by_id(user.role_id)

        tokens = GenerateTokenUseCase(self.authentication_repository).generate_tokens(user.id)

        return (
            LoginBoundaries.output_boundary(
                access=tokens["access"],
                refresh=tokens["refresh"],
                expires_in=tokens["expires_in"],
                user=user,
                role=role,
            ),
            user,
        )