
from activity.activity_manager.activity_constants import ACTION_UPDATED
from activity.domain.application.usecases.boundaries.activity_boundaries import (
    ActivityBoundaries,
)


class UpdateActivityUseCase:

    def __init__(self, activity_repository):
        self.activity_repository = activity_repository

    def update_activity(self, activity_data):

        activity_data.action = ACTION_UPDATED

        entity = ActivityBoundaries.input_boundary(activity_data)
        saved_activity = self.activity_repository.record(entity)

        return ActivityBoundaries.output_boundary(saved_activity)
