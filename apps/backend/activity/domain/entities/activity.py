
from datetime import datetime
from typing import Optional

from common.exceptions.validation_error import ValidationError
from activity.infrastructure.error_list.activity_error_list import (
    ActivityErrorList,
)


class ActivityEntity:

    def __init__(
        self,
        id: Optional[int],
        action: str,
        module: str,
        message: str,
        actor_id: Optional[int] = None,
        actor_name: Optional[str] = None,
        entity_id: Optional[int] = None,
        changes: Optional[dict] = None,
        created_at: Optional[datetime] = None,
    ):
        self.id = id
        self.action = action
        self.module = module
        self.message = message
        self.actor_id = actor_id
        self.actor_name = actor_name
        self.entity_id = entity_id
        self.changes = changes
        self.created_at = created_at

    # ID
    def get_id(self):
        return self._id

    def set_id(self, value):
        self._id = value

    id = property(get_id, set_id)

    # ACTION
    def get_action(self):
        return self._action

    def set_action(self, value):
        if not value:
            ValidationError.raise_error(
                ActivityErrorList.MSG_ACTION_REQUIRED
            )
        self._action = value

    action = property(get_action, set_action)

    # MODULE
    def get_module(self):
        return self._module

    def set_module(self, value):
        if not value:
            ValidationError.raise_error(
                ActivityErrorList.MSG_MODULE_REQUIRED
            )
        self._module = value

    module = property(get_module, set_module)

    # MESSAGE
    def get_message(self):
        return self._message

    def set_message(self, value):
        if not value:
            ValidationError.raise_error(
                ActivityErrorList.MSG_MESSAGE_REQUIRED
            )
        self._message = value

    message = property(get_message, set_message)

    # ACTOR ID
    def get_actor_id(self):
        return self._actor_id

    def set_actor_id(self, value):
        self._actor_id = value

    actor_id = property(get_actor_id, set_actor_id)

    # ACTOR NAME
    def get_actor_name(self):
        return self._actor_name

    def set_actor_name(self, value):
        self._actor_name = value

    actor_name = property(get_actor_name, set_actor_name)

    # ENTITY ID
    def get_entity_id(self):
        return self._entity_id

    def set_entity_id(self, value):
        self._entity_id = value

    entity_id = property(get_entity_id, set_entity_id)

    # CHANGES
    def get_changes(self):
        return self._changes

    def set_changes(self, value):
        self._changes = value

    changes = property(get_changes, set_changes)

    # CREATED AT
    def get_created_at(self):
        return self._created_at

    def set_created_at(self, value):
        self._created_at = value

    created_at = property(get_created_at, set_created_at)
