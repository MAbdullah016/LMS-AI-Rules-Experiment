from rest_framework import serializers


class ApplicantResponseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    user_id = serializers.IntegerField()
    cnic = serializers.CharField()
    province = serializers.CharField()
    gender = serializers.CharField()
    is_person_with_disability = serializers.CharField()
    segment = serializers.CharField()
    heard_about = serializers.CharField()
    application_status = serializers.CharField()