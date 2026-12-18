from rest_framework import serializers


class ApplicantResponseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    user_id = serializers.IntegerField(allow_null=True)
    name = serializers.CharField()
    email = serializers.CharField()
    mobile = serializers.CharField()
    cnic = serializers.CharField()
    province = serializers.CharField()
    gender = serializers.CharField()
    is_person_with_disability = serializers.BooleanField()
    segment = serializers.CharField()
    heard_about = serializers.CharField()
    application_status = serializers.CharField()
    course_id = serializers.IntegerField(allow_null=True)
    rejection_reason = serializers.CharField(allow_null=True, required=False)


class RegisterApplicantResponseSerializer(serializers.Serializer):
    applicant_id = serializers.IntegerField()
    status = serializers.CharField()
    course_id = serializers.IntegerField(allow_null=True)
    access = serializers.CharField()
    refresh = serializers.CharField()
    expires_in = serializers.IntegerField()