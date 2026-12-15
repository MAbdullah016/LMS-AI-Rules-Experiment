
from typing import List, Optional

from activity.domain.entities.activity import ActivityEntity
from activity.models.activity import Activity as ActivityModel
from activity.operations.activity import ActivityOperations


def _to_entity(model: ActivityModel) -> ActivityEntity:
    return ActivityEntity(
        id=model.id,
        action=model.action,
        module=model.module,
        message=model.message,
        actor_id=model.actor_id,
        actor_name=model.actor_name,
        entity_id=model.entity_id,
        changes=model.changes,
        created_at=model.created_at,
    )


class DjangoActivityRepository:

    def record(self, activity: ActivityEntity) -> ActivityEntity:

        model = ActivityOperations.record(
            actor_id=activity.actor_id,
            actor_name=activity.actor_name,
            action=activity.action,
            module=activity.module,
            message=activity.message,
            entity_id=activity.entity_id,
            changes=activity.changes,
        )

        return _to_entity(model)

    def list_all(
        self,
        actor_id: Optional[int] = None,
        action: Optional[str] = None,
        module: Optional[str] = None,
    ) -> List[ActivityEntity]:

        records = ActivityOperations.list_all(
            actor_id=actor_id,
            action=action,
            module=module,
        )

        return [_to_entity(record) for record in records]

    def get_by_id(
        self,
        activity_id: int,
    ) -> Optional[ActivityEntity]:

        try:
            activity = ActivityOperations.get_by_id(activity_id)
            return _to_entity(activity)

        except ActivityModel.DoesNotExist:
            return None
