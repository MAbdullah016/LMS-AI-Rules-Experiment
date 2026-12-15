from user_authentication.domain.application.interfaces.login_data import LoginDataInterface

class LoginBoundaries:

    @classmethod
    def output_boundary(cls, access, refresh, expires_in, user, role):
        return LoginDataInterface(
            access=access,
            refresh=refresh,
            expires_in=expires_in,
            user_id=user.id,
            name=user.name,
            role=role.code,
            is_superuser=user.is_superuser
        )