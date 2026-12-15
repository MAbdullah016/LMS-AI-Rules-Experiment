from datetime import datetime, timezone
from typing import Dict, List, Optional

from common.pagination.pagination import PaginatedEntityPage
from users.domain.entities.user import UserEntity


class InMemoryUserRepository:

    def __init__(self):
        self._users: Dict[int, UserEntity] = {}
        self._created_at: Dict[int, datetime] = {}
        self._passwords: Dict[int, str] = {}
        self._next_id = 1

    def create(self, user: UserEntity) -> UserEntity:
        user.id = self._next_id
        self._next_id += 1

        self._users[user.id] = user
        self._created_at[user.id] = datetime.now(timezone.utc)

        return user

    def get_by_id(self, user_id: int) -> Optional[UserEntity]:
        return self._users.get(user_id)

    def get_by_email(self, email: str) -> Optional[UserEntity]:
        for user in self._users.values():
            if user.email == email:
                return user

        return None

    def _ordered_users(self) -> List[UserEntity]:
        users = list(self._users.values())

        users.sort(
            key=lambda user: (
                -self._created_at[user.id].timestamp(),
                user.id,
            )
        )

        return users

    def list_all(self, role_id: Optional[int] = None) -> List[UserEntity]:
        users = list(self._users.values())

        if role_id is not None:
            users = [user for user in users if user.role_id == role_id]

        return users

    def get_paginated_users(
        self,
        limit: int,
        offset: int,
    ) -> PaginatedEntityPage[UserEntity]:
        """
        Returns paginated users ordered by -created_at, id.

        Count includes all stored users, including inactive users.
        """

        ordered = self._ordered_users()
        total = len(ordered)
        page = ordered[offset:offset + limit]

        return PaginatedEntityPage(
            items=page,
            total_count=total,
        )

    def update(self, user: UserEntity) -> UserEntity:
        existing = self._users[user.id]

        existing.name = user.name
        existing.email = user.email
        existing.cnic = user.cnic
        existing.phone_number = user.phone_number
        existing.gender = user.gender
        existing.role_id = user.role_id
        existing.is_active = user.is_active

        return existing

    def delete(self, user_id: int) -> UserEntity:
        user = self._users.pop(user_id)
        self._created_at.pop(user_id, None)
        self._passwords.pop(user_id, None)
        return user

    def exists_by_role_id(self, role_id: int) -> bool:
        return any(user.role_id == role_id for user in self._users.values())

    def verify_password(
        self,
        identifier: str,
        password: str,
        user_id: Optional[int] = None,
    ) -> Optional[UserEntity]:
        user = None

        if user_id is not None:
            user = self._users.get(user_id)
        elif "@" in identifier:
            user = self.get_by_email(identifier.lower())

        if user is None:
            return None

        stored = self._passwords.get(user.id)

        if stored is None or stored != password:
            return None

        return user

    def touch_last_login(self, user_id: int) -> None:
        user = self._users.get(user_id)

        if user is not None:
            user.last_login = datetime.now(timezone.utc)

    def has_password(self, user_id: int) -> bool:
        return user_id in self._passwords

    def set_password(self, user_id: int, password: str) -> UserEntity:
        self._passwords[user_id] = password
        return self._users[user_id]

    def deactivate(self, user_id: int) -> UserEntity:
        return self.delete(user_id)

    def clear(self) -> None:
        self._users.clear()
        self._created_at.clear()
        self._passwords.clear()
        self._next_id = 1