"""NOT EXECUTED IN THIS SANDBOX — requires djangorestframework. See
users/serializers/user.py. Read-only: there's no request serializer
here at all, since nothing accepts activity input over HTTP — see
views/activity.py, which only wires GET."""

from rest_framework import serializers


class ActivityResponseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    actor_id = serializers.IntegerField(allow_null=True)
    actor_name = serializers.CharField()
    action = serializers.CharField()
    module = serializers.CharField()
    message = serializers.CharField()
    entity_id = serializers.IntegerField(allow_null=True)
    changes = serializers.JSONField(allow_null=True)
    created_at = serializers.DateTimeField()