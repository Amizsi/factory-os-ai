
from rest_framework import serializers
from .models import Report, ReportExecution, ReportTemplate, ReportFormat, ReportSchedule


class ReportSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source="created_by.full_name", read_only=True)

    class Meta:
        model = Report
        fields = "__all__"
        read_only_fields = ["tenant", "version", "last_generated_at", "created_at", "updated_at"]


class ReportListSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source="created_by.full_name", read_only=True)

    class Meta:
        model = Report
        fields = ["id", "name", "category", "report_type", "format", "schedule", "is_published", "last_generated_at", "version", "updated_at", "created_by_name"]


class ReportExecutionSerializer(serializers.ModelSerializer):
    triggered_by_name = serializers.CharField(source="triggered_by.full_name", read_only=True)

    class Meta:
        model = ReportExecution
        fields = "__all__"
        read_only_fields = ["tenant", "started_at"]


class ReportTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportTemplate
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at"]


class ReportGenerateSerializer(serializers.Serializer):
    format = serializers.ChoiceField(choices=ReportFormat.choices, required=False)
    filters = serializers.JSONField(required=False)


class ReportScheduleSerializer(serializers.Serializer):
    schedule = serializers.ChoiceField(choices=ReportSchedule.choices)
    cron_expression = serializers.CharField(required=False)
    recipients = serializers.ListField(child=serializers.EmailField(), required=False)
