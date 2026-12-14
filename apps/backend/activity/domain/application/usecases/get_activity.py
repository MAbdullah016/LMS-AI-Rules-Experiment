from typing import List, Optional, Union

from activity.domain.application.interfaces.activity_data import (
    ActivityDataInterface,
)

from activity.domain.application.usecases.boundaries.activity_boundaries import (
    ActivityBoundaries,
)

from common.exceptions.validation_error import ValidationError

from activity.infrastructure.error_list.activity_error_list import (
    ActivityErrorList,
)


class GetActivityUseCase:
    """
    Retrieves a single activity record or a list of activity records
    with optional filters.
    """

    def __init__(self, activity_repository):
        self.activity_repository = activity_repository

    def execute(
        self,
        activity_id: Optional[int] = None,
        actor_id: Optional[int] = None,
        action: Optional[str] = None,
        module: Optional[str] = None,
    ) -> Union[ActivityDataInterface, List[ActivityDataInterface]]:

        if activity_id is not None and not isinstance(activity_id, int):
            ValidationError.raise_error(
                ActivityErrorList.ACTIVITY_ID_iNVALID_TYPE
            )

        if activity_id is not None:

            activity = self.activity_repository.get_by_id(activity_id)

            if activity is None:
                ValidationError.raise_error(
                    ActivityErrorList.MSG_ACTIVITY_NOT_FOUND
                )

            return ActivityBoundaries.output_boundary(activity)

        records = self.activity_repository.list_all(
            actor_id=actor_id,
            action=action,
            module=module,
        )

        return [
            ActivityBoundaries.output_boundary(activity)
            for activity in records
        ]