
from rest_framework import serializers


class RegistrationSerializer(serializers.Serializer):

    full_name = serializers.CharField(max_length=50)
    email = serializers.EmailField()
    mobile = serializers.CharField(
        required=False,
        allow_blank=True,
    )
    cnic = serializers.CharField()
    province = serializers.CharField()
    gender = serializers.CharField()
    is_person_with_disability = serializers.CharField(
    required=False,
    allow_blank=True,
    allow_null=True,
    )
    segment = serializers.CharField()
    heard_about = serializers.CharField()


class RegistrationResponseSerializer(serializers.Serializer):

    user_id = serializers.IntegerField()
    applicant_id = serializers.IntegerField()
    application_status = serializers.CharField()
    access = serializers.CharField()
    refresh = serializers.CharField()
    expires_in = serializers.IntegerField()
