# Phase 5 — Serializers
from rest_framework import serializers
from .models import (
    Provider, Analysis, ChatSession, ChatMessage,
    PredictionModel, PredictionResult, RCAAnalysis,
    ExportJob, ExportTemplate, ReportTemplate, ReportSchedule, ShareLink
)


class ProviderSerializer(serializers.ModelSerializer):
    provider_type_display = serializers.SerializerMethodField()

    class Meta:
        model = Provider
        exclude = ["api_key_encrypted"]
        read_only_fields = ["last_health_check", "last_health_check_ok"]

    def get_provider_type_display(self, obj):
        return obj.get_provider_type_display()


class ProviderWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Provider
        fields = "__all__"


class AnalysisSerializer(serializers.ModelSerializer):
    operation_display = serializers.SerializerMethodField()
    analysis_type_display = serializers.SerializerMethodField()

    class Meta:
        model = Analysis
        fields = "__all__"
        read_only_fields = ["execution_time_ms"]

    def get_operation_display(self, obj):
        return obj.get_operation_display()

    def get_analysis_type_display(self, obj):
        return obj.get_analysis_type_display()


class ChatSessionSerializer(serializers.ModelSerializer):
    message_count = serializers.SerializerMethodField()

    class Meta:
        model = ChatSession
        fields = "__all__"
        read_only_fields = ["total_messages", "total_tokens", "total_cost"]

    def get_message_count(self, obj):
        return obj.messages.count()


class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = "__all__"
        read_only_fields = ["tokens_input", "tokens_output", "cost", "latency_ms"]


class PredictionModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = PredictionModel
        fields = "__all__"


class PredictionResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = PredictionResult
        fields = "__all__"


class RCAAnalysisSerializer(serializers.ModelSerializer):
    method_display = serializers.SerializerMethodField()

    class Meta:
        model = RCAAnalysis
        fields = "__all__"

    def get_method_display(self, obj):
        return obj.get_method_display()


class ExportJobSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExportJob
        fields = "__all__"
        read_only_fields = ["file_size", "file_path", "status", "error_message"]


class ExportTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExportTemplate
        fields = "__all__"


class ReportTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportTemplate
        fields = "__all__"


class ReportScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportSchedule
        fields = "__all__"


class ShareLinkSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShareLink
        fields = "__all__"
        read_only_fields = ["token", "current_views"]
