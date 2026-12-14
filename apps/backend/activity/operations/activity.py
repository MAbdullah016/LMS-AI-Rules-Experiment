"""ActivityOperations — the actual Django ORM operations, mirroring
UserOperations. Only record()/filter() are used — see
ActivityRepository's docstring on why there's no update/delete here."""

from activity.models.activity import Activity as ActivityModel


class ActivityOperations:

    @staticmethod
    def record(**fields):
        return ActivityModel.objects.create(**fields)

    @staticmethod
    def get_by_id(activity_id):
        return ActivityModel.objects.select_related("actor").get(pk=activity_id)

    @staticmethod
    def list_all(actor_id=None, action=None, module=None):
        queryset = ActivityModel.objects.select_related("actor").all()

        if actor_id is not None:
            queryset = queryset.filter(actor_id=actor_id)

        if action:
            queryset = queryset.filter(action=action)

        if module:
            queryset = queryset.filter(module=module)

        return list(queryset)