from typing import List, Optional


from activity.domain.entities.activity import ActivityEntity


class InMemoryActivityRepository():
    def __init__(self):
        self._records = {}
        self._next_id = 1

    def record(self, activity: ActivityEntity) -> ActivityEntity:
        activity.id = self._next_id
        self._next_id += 1
        self._records[activity.id] = activity
        return activity

    def list_all(
        self,
        actor_id: Optional[int] = None,
        action: Optional[str] = None,
        module: Optional[str] = None,
    ) -> List[ActivityEntity]:
        values = list(self._records.values())
        if actor_id is not None:
            values = [a for a in values if a.actor_id == actor_id]
        if action:
            values = [a for a in values if a.action == action]
        if module:
            values = [a for a in values if a.module == module]
        return sorted(values, key=lambda a: a.id)
    
    def get_by_id(self, activity_id: int) -> Optional[ActivityEntity]:
        return self._records.get(activity_id)
    
    def delete_all(self, module: Optional[str] = None) -> None:
        if module is None:
            self._records.clear()
        else:
            self._records = {
                activity_id: activity
                for activity_id, activity in self._records.items()
                if activity.module != module
            }

    def clear(self) -> None:
        """See InMemoryUserRepository.clear()'s docstring — same reason,
        same shape."""
        self._records.clear()
        self._next_id = 1
