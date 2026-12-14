from activity.activity_manager.activity_constants import ACTION_DELETED

from activity.domain.application.usecases.boundaries.activity_boundaries import (
    ActivityBoundaries,
)


class DeleteActivityUseCase:

    def __init__(self, activity_repository):
        self.activity_repository = activity_repository

    def delete_activity(self, activity_data):

        activity_data.action = ACTION_DELETED

        entity = ActivityBoundaries.input_boundary(activity_data)

        saved_activity = self.activity_repository.record(entity)

        result = ActivityBoundaries.output_boundary(saved_activity)

        return result