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

        self._tokens: Dict[str, dict] = {}

    @staticmethod
    def _hash_token(token: str) -> str:
        return hashlib.sha256(token.encode("utf-8")).hexdigest()

    def verify_password(
        self,
        identifier: str,
        password: str,
        user_id: Optional[int] = None,
    ) -> Optional[UserEntity]:

        return self.user_repository.verify_password(
            identifier,
            password,
            user_id=user_id,
        )

    def touch_last_login(self, user_id: int) -> None:
        self.user_repository.touch_last_login(user_id)

    def generate_password_setup_token(self, user_id: int) -> str:

        token = secrets.token_urlsafe(32)
        token_hash = self._hash_token(token)

        self._tokens[token_hash] = {
            "user_id": user_id,
            "expires_at": datetime.now(timezone.utc) + self.token_lifetime,
            "used_at": None,
        }

        return token

    def get_valid_user_id(self, token: str) -> Optional[int]:

        token_hash = self._hash_token(token)
        token_data = self._tokens.get(token_hash)

        if token_data is None:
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

    def mark_token_as_used(self, token: str) -> None:

        token_hash = self._hash_token(token)
        token_data = self._tokens.get(token_hash)

        if token_data is not None:
            token_data["used_at"] = datetime.now(timezone.utc)