from activity.activity_manager.activity_helper import ActivityHelper


class ActivityCoordinator:

    def __init__(self):
        self.activity_helper = ActivityHelper()

    def track_activity(self, request, result, old_data=None, new_data=None):
        self.activity_helper.record_activity(
            request=request,
            result=result,
            old_data=old_data,
            new_data=new_data,
        )
