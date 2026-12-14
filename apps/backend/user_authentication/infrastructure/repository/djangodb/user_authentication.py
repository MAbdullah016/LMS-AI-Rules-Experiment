
import uuid
import jwt

from typing import Optional
from datetime import datetime, timedelta, timezone

from django.conf import settings
from django.core.mail import send_mail

from users.domain.entities.user import UserEntity
from users.models.user import User as UserModel

from user_authentication.operations.user_authentication import UserAuthenticationOperations


def _to_entity(model: UserModel) -> UserEntity:
    return UserEntity(
        id=model.id,
        name=model.name,
        email=model.email,
        phone_number=model.phone_number,
        role_id=model.role_id,
        is_active=model.is_active,
        last_login=model.last_login
    )


class DjangoUserAuthenticationRepository:

    # ------------------------------------------
    # Password Authentication
    # ------------------------------------------

    def verify_password(self, identifier: str, password: str, user_id: Optional[int] = None) -> Optional[UserEntity]:

        model = UserAuthenticationOperations.check_password(identifier, password, user_id=user_id)

        if model is None:
            return None

        return _to_entity(model)

    def touch_last_login(self, user_id: int) -> None:
        UserAuthenticationOperations.touch_last_login(user_id)

    # ------------------------------------------
    # Password Setup / Reset Tokens
    # ------------------------------------------

    def generate_password_setup_token(self, user_id: int, token_purpose: str) -> str:

        return UserAuthenticationOperations.generate_password_setup_token(user_id, token_purpose)

    def get_valid_user_id(self, token: str, token_purpose: str) -> Optional[int]:

        return UserAuthenticationOperations.get_valid_user_id(token, token_purpose)

    def has_password(self, user_id: int) -> bool:
        return UserAuthenticationOperations.has_password(user_id)

    def set_password(self, user_id: int, password: str) -> UserEntity:
        model = UserAuthenticationOperations.set_password(user_id, password)
        return _to_entity(model)

    def mark_token_as_used(self, token: str, token_purpose: str) -> None:
        UserAuthenticationOperations.mark_token_as_used(token, token_purpose)

    def reset_password(self, token: str, token_purpose: str, password: str) -> Optional[UserEntity]:

        model = UserAuthenticationOperations.reset_password(token, token_purpose, password)

        if model is None:
            return None

        return _to_entity(model)

    def send_password_reset_email(self, email: str, token: str) -> None:

        reset_url = f"{settings.PASSWORD_RESET_FRONTEND_URL}?token={token}"

        send_mail(
            subject="Reset Your Password",
            message=f"Use the following link to reset your password: {reset_url}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=False
        )

    # ------------------------------------------
    # JWT Token Generation / Verification
    # ------------------------------------------

    def _generate_token(self, user_id: int, token_type: str, lifetime: timedelta) -> str:

        now = datetime.now(timezone.utc)

        payload = {
            "user_id": user_id,
            "token_type": token_type,
            "jti": str(uuid.uuid4()),
            "iat": now,
            "exp": now + lifetime,
            "iss": settings.JWT_ISSUER,
            "aud": settings.JWT_AUDIENCE,
        }

        return jwt.encode(
            payload,
            settings.JWT_SECRET_KEY,
            algorithm=settings.JWT_ALGORITHM
        )

    def _decode_token(self, token: str, expected_type: str):

        try:
            payload = jwt.decode(
                token,
                settings.JWT_SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM],
                issuer=settings.JWT_ISSUER,
                audience=settings.JWT_AUDIENCE
            )

            if payload.get("token_type") != expected_type:
                raise jwt.InvalidTokenError()

            return payload

        except jwt.InvalidTokenError:
            return None

    def generate_tokens(self, user_id: int) -> dict:

        access_token = self._generate_token(
            user_id,
            "access",
            settings.JWT_ACCESS_TOKEN_LIFETIME
        )

        refresh_token = self._generate_token(
            user_id,
            "refresh",
            settings.JWT_REFRESH_TOKEN_LIFETIME
        )

        return {
            "access": access_token,
            "refresh": refresh_token,
            "expires_in": int(
                settings.JWT_ACCESS_TOKEN_LIFETIME.total_seconds()
            )
        }

    def refresh_access_token(self, refresh_token: str) -> Optional[dict]:

        payload = self._decode_token(refresh_token, "refresh")

        if payload is None:
            return None

        if UserAuthenticationOperations.is_token_blacklisted(
            payload["jti"]
        ):
            return None

        access_token = self._generate_token(
            payload["user_id"],
            "access",
            settings.JWT_ACCESS_TOKEN_LIFETIME
        )

        return {
            "access": access_token,
            "expires_in": int(
                settings.JWT_ACCESS_TOKEN_LIFETIME.total_seconds()
            )
        }

    def blacklist_refresh_token(self, refresh_token: str) -> Optional[int]:

        payload = self._decode_token(refresh_token, "refresh")

        if payload is None:
            return None

        UserAuthenticationOperations.blacklist_token(
            jti=payload["jti"],
            expires_at=datetime.fromtimestamp(
                payload["exp"],
                tz=timezone.utc
            )
        )

        return payload["user_id"]

    def verify_access_token(self, access_token: str) -> Optional[int]:

        payload = self._decode_token(access_token, "access")

        if payload is None:
            return None

        return payload["user_id"]
