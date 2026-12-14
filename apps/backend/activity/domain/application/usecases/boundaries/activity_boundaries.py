from activity.domain.application.interfaces.activity_data import ActivityDataInterface
from activity.domain.entities.activity import ActivityEntity


class ActivityBoundaries:
    @classmethod
    def input_boundary(cls, activity_data: ActivityDataInterface) -> ActivityEntity:
        return ActivityEntity(
            id=activity_data.id,
            action=activity_data.action,
            module=activity_data.module,
            message=activity_data.message,
            actor_id=activity_data.actor_id,
            actor_name = activity_data.actor_name,
            entity_id=activity_data.entity_id,
            changes=activity_data.changes,
        )

    @classmethod
    def output_boundary(cls, activity: ActivityEntity) -> ActivityDataInterface:
        return ActivityDataInterface(
            id=activity.id,
            action=activity.action,
            module=activity.module,
            message=activity.message,
            actor_id=activity.actor_id,
            actor_name = activity.actor_name,
            entity_id=activity.entity_id,
            changes=activity.changes,
            created_at=activity.created_at,
        )
