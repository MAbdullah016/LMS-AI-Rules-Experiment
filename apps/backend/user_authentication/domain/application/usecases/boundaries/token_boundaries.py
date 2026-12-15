from user_authentication.domain.application.interfaces.token_data import TokenDataInterface


class TokenBoundaries:

    @staticmethod
    def output_boundary(data: dict) -> TokenDataInterface:
        return TokenDataInterface(
            access=data["access"],
            refresh=data["refresh"],
            expires_in=data["expires_in"],
        )