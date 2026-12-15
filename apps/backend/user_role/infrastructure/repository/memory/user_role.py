from typing import Dict, List, Optional

from user_role.domain.entities.user_role import UserRoleEntity


_SEED_ROLES = [
    UserRoleEntity(id=1, code="ADMIN", label="Administrator"),
    UserRoleEntity(id=2, code="INSTRUCTOR", label="Instructor"),
    UserRoleEntity(id=3, code="LEARNER", label="Learner"),
    UserRoleEntity(id=4, code="APPLICANT", label="Applicant"),
]


class InMemoryUserRoleRepository:

    def __init__(self):
        self._roles: Dict[str, UserRoleEntity] = {
            role.code: role for role in _SEED_ROLES
        }

    def create(self, role: UserRoleEntity) -> UserRoleEntity:
        role.id = self._get_next_id()

        code = role.code.strip().upper()
        role.code = code
        role.label = role.label.strip()

        self._roles[code] = role

        return role

    def get_by_code(self, code: str) -> Optional[UserRoleEntity]:
        return self._roles.get(code.strip().upper())

    def get_by_id(self, role_id: int) -> Optional[UserRoleEntity]:
        for role in self._roles.values():
            if role.id == role_id:
                return role

        return None

    def list_all(self) -> List[UserRoleEntity]:
        return list(self._roles.values())

    def update(
        self,
        role: UserRoleEntity,
    ) -> Optional[UserRoleEntity]:

        existing = self.get_by_id(role.id)

        if existing is None:
            return None

        code = role.code.strip().upper()

        if existing.code != code:
            del self._roles[existing.code]

        role.code = code
        role.label = role.label.strip()

        self._roles[code] = role

        return role

    def delete(self, role_id: int) -> Optional[UserRoleEntity]:
        role = self.get_by_id(role_id)

        if role is None:
            return None

        del self._roles[role.code]

        return role

    def clear(self) -> None:
        self._roles = {
            role.code: UserRoleEntity(
                id=role.id,
                code=role.code,
                label=role.label,
            )
            for role in _SEED_ROLES
        }

    def _get_next_id(self) -> int:
        if not self._roles:
            return 1

        return max(role.id for role in self._roles.values()) + 1