
import hashlib
import secrets

from datetime import datetime, timedelta, timezone
from typing import Dict, Optional

from users.domain.entities.user import UserEntity
from users.infrastructure.repository.memory.user import InMemoryUserRepository


class InMemoryUserAuthenticationRepository:

    def __init__(self, user_repository: InMemoryUserRepository, token_lifetime_minutes: int = 15):
        self.user_repository = user_repository
        self.token_lifetime = timedelta(minutes=token_lifetime_minutes)
        self.refresh_token_lifetime = timedelta(days=7)

        self._tokens: Dict[str, dict] = {}
        self._jwt_tokens: Dict[str, dict] = {}

    @staticmethod
    def _hash_token(token: str) -> str:
        return hashlib.sha256(token.encode("utf-8")).hexdigest()

    # ------------------------------------------
    # Password Authentication
    # ------------------------------------------

    def verify_password(self, identifier: str, password: str, user_id: Optional[int] = None) -> Optional[UserEntity]:

        return self.user_repository.verify_password(
            identifier,
            password,
            user_id=user_id
        )

    def touch_last_login(self, user_id: int) -> None:
        self.user_repository.touch_last_login(user_id)

    # ------------------------------------------
    # Password Setup / Reset Tokens
    # ------------------------------------------

    def generate_password_setup_token(self, user_id: int, token_purpose: str) -> str:

        token = secrets.token_urlsafe(32)
        token_hash = self._hash_token(token)

        self._tokens[token_hash] = {
            "user_id": user_id,
            "token_purpose": token_purpose,
            "expires_at": datetime.now(timezone.utc) + self.token_lifetime,
            "used_at": None
        }

        return token

    def get_valid_user_id(self, token: str, token_purpose: str) -> Optional[int]:

        token_hash = self._hash_token(token)
        token_data = self._tokens.get(token_hash)

        if token_data is None:
            return None

        if token_data["token_purpose"] != token_purpose:
            return None

        if token_data["used_at"] is not None:
            return None

        if datetime.now(timezone.utc) >= token_data["expires_at"]:
            return None

        return token_data["user_id"]

    def has_password(self, user_id: int) -> bool:
        return self.user_repository.has_password(user_id)

    def set_password(self, user_id: int, password: str) -> UserEntity:
        return self.user_repository.set_password(user_id, password)

    def mark_token_as_used(self, token: str, token_purpose: str) -> None:

        token_hash = self._hash_token(token)
        token_data = self._tokens.get(token_hash)

        if token_data is not None and token_data["token_purpose"] == token_purpose:
            token_data["used_at"] = datetime.now(timezone.utc)

    def reset_password(self, token: str, token_purpose: str, password: str) -> Optional[UserEntity]:

        user_id = self.get_valid_user_id(token, token_purpose)

        if user_id is None:
            return None

        user = self.user_repository.set_password(user_id, password)

        self.mark_token_as_used(token, token_purpose)

        return user

    # ------------------------------------------
    # JWT Token Generation
    # ------------------------------------------

    def _generate_token(self, user_id: int, token_type: str, lifetime: timedelta) -> str:

        token = secrets.token_urlsafe(48)
        token_hash = self._hash_token(token)

        self._jwt_tokens[token_hash] = {
            "user_id": user_id,
            "token_type": token_type,
            "expires_at": datetime.now(timezone.utc) + lifetime,
            "is_blacklisted": False
        }

        return token

    def _get_valid_jwt_token(
        self,
        token: str,
        expected_type: str
    ) -> Optional[dict]:

        token_hash = self._hash_token(token)
        token_data = self._jwt_tokens.get(token_hash)

        if token_data is None:
            return None

        if token_data["token_type"] != expected_type:
            return None

        if token_data["is_blacklisted"]:
            return None

        if datetime.now(timezone.utc) >= token_data["expires_at"]:
            return None

        return token_data

    def generate_tokens(self, user_id: int) -> dict:

        access_token = self._generate_token(
            user_id,
            "access",
            self.token_lifetime
        )

        refresh_token = self._generate_token(
            user_id,
            "refresh",
            self.refresh_token_lifetime
        )

        return {
            "access": access_token,
            "refresh": refresh_token,
            "expires_in": int(self.token_lifetime.total_seconds())
        }

    # ------------------------------------------
    # JWT Refresh Token Operations
    # ------------------------------------------

    def refresh_access_token(self, refresh_token: str) -> Optional[dict]:

        token_data = self._get_valid_jwt_token(
            refresh_token,
            "refresh"
        )

        if token_data is None:
            return None

        access_token = self._generate_token(
            token_data["user_id"],
            "access",
            self.token_lifetime
        )

        return {
            "access": access_token,
            "expires_in": int(self.token_lifetime.total_seconds())
        }

    # ------------------------------------------
    # JWT Blacklist Operations
    # ------------------------------------------

    def blacklist_refresh_token(self, refresh_token: str) -> Optional[int]:

        token_data = self._get_valid_jwt_token(
            refresh_token,
            "refresh"
        )

        if token_data is None:
            return None

        token_data["is_blacklisted"] = True

        return token_data["user_id"]

    # ------------------------------------------
    # JWT Access Token Verification
    # ------------------------------------------

    def verify_access_token(self, access_token: str) -> Optional[int]:

        token_data = self._get_valid_jwt_token(
            access_token,
            "access"
        )

        if token_data is None:
            return None

        return token_data["user_id"]

    # ------------------------------------------
    # Clear Memory
    # ------------------------------------------

    def clear(self):
        self._tokens.clear()
        self._jwt_tokens.clear()
