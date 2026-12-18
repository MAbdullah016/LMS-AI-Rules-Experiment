from user_role.domain.entities.user_role import UserRoleEntity


_SEED_ROLES = [
    UserRoleEntity(id=1, code="ADMIN", label="Administrator"),
    UserRoleEntity(id=2, code="INSTRUCTOR", label="Instructor"),
    UserRoleEntity(id=3, code="LEARNER", label="Learner"),
]


class InMemoryUserRoleRepository:

    def __init__(self):
        self._roles = {role.code: role for role in _SEED_ROLES}

    def get_by_code(self, code: str):
        return self._roles.get(code)

    def list_all(self):
        return list(self._roles.values())

    def get_by_id(self, role_id: int):
        for role in self._roles.values():
            if role.id == role_id:
                return role

        return None

    def create(self, role_entity):
        role_entity.id = self._get_next_id()

        self._roles[role_entity.code] = role_entity

        return role_entity

    def update(self, role_entity):
        existing = self.get_by_id(role_entity.id)

        if existing is None:
            return None

        if existing.code != role_entity.code:
            del self._roles[existing.code]

        self._roles[role_entity.code] = role_entity

        return role_entity

    def delete(self, role_id: int):
        role = self.get_by_id(role_id)

        if role is None:
            return None

        del self._roles[role.code]

        return role

    def clear(self):
        self._roles = {role.code: role for role in _SEED_ROLES}

    def _get_next_id(self):
        if not self._roles:
            return 1

        return max(role.id for role in self._roles.values()) + 1