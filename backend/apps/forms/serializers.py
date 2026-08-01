
from rest_framework import serializers
from .models import Form, FormField, FormSubmission


class FormFieldSerializer(serializers.ModelSerializer):
    class Meta:
        model = FormField
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]


class FormSerializer(serializers.ModelSerializer):
    fields = FormFieldSerializer(many=True, read_only=True)

    class Meta:
        model = Form
        fields = "__all__"
        read_only_fields = ["tenant", "version", "created_at", "updated_at"]


class FormListSerializer(serializers.ModelSerializer):
    submission_count = serializers.SerializerMethodField()

    class Meta:
        model = Form
        fields = ["id", "name", "code", "category", "status", "version", "is_template", "submission_count", "created_at"]

    def get_submission_count(self, obj):
        return obj.submissions.count()


class FormSubmissionSerializer(serializers.ModelSerializer):
    submitted_by_name = serializers.CharField(source="submitted_by.full_name", read_only=True)

    class Meta:
        model = FormSubmission
        fields = "__all__"
        read_only_fields = ["tenant", "submitted_at", "version", "updated_at"]


class FormSubmitSerializer(serializers.Serializer):
    data = serializers.JSONField()
    geo_location = serializers.JSONField(required=False)
    device_info = serializers.JSONField(required=False)


class FormApproveSerializer(serializers.Serializer):
    approved = serializers.BooleanField()
    rejection_reason = serializers.CharField(required=False)
