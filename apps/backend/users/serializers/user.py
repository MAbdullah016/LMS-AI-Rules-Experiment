"""NOT EXECUTED IN THIS SANDBOX — requires djangorestframework. See
users/models/user.py.

Response representation only — per the boss's explicit instruction,
this file is not where input validation happens (that's UserEntity,
exclusively) and it doesn't build the request side of things either:
CreateUserRequestSerializer/UpdateUserRequestSerializer were removed.
users/views/user.py builds a UserDataInterface directly from
request.data instead — see that file's module docstring.

UserResponseSerializer's field names deliberately match
UserDataInterface's attributes one-to-one, so views pass the
UserDataInterface object straight in (UserResponseSerializer(user).data)
with no dict-conversion step in between."""
from rest_framework import serializers


class UserResponseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    email = serializers.CharField()
    phone_number = serializers.CharField()
    role_id = serializers.IntegerField()
    is_active = serializers.BooleanField()
    last_login = serializers.DateTimeField(allow_null=True)
    created_at = serializers.DateTimeField(allow_null=True)

