from rest_framework import serializers


class CourseResponseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    title = serializers.CharField()
    vendor_name = serializers.CharField()
    vue_exam_number = serializers.CharField(allow_null=True)
    passing_grade_label = serializers.CharField()
    description = serializers.CharField(allow_null=True)
    sort_order = serializers.IntegerField()
    status = serializers.CharField()


class AdminCourseResponseSerializer(CourseResponseSerializer):
    slug = serializers.CharField(allow_null=True)