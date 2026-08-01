from django.contrib import admin
from apps.ai_providers.models import *

@admin.register(Provider)
class ProviderAdmin(admin.ModelAdmin):
    list_display = ["name", "provider_type", "status", "priority", "is_active"]
    list_filter = ["provider_type", "status", "is_active"]
    search_fields = ["name"]

@admin.register(Analysis)
class AnalysisAdmin(admin.ModelAdmin):
    list_display = ["operation", "analysis_type", "status", "created_at"]
    list_filter = ["analysis_type", "operation", "status"]

@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ["title", "user", "total_messages", "created_at"]

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ["role", "session", "created_at"]
    list_filter = ["role"]

@admin.register(PredictionModel)
class PredictionModelAdmin(admin.ModelAdmin):
    list_display = ["name", "model_type", "algorithm", "accuracy", "is_active"]

@admin.register(PredictionResult)
class PredictionResultAdmin(admin.ModelAdmin):
    list_display = ["model", "prediction_date", "predicted_value", "actual_value"]

@admin.register(RCAAnalysis)
class RCAAnalysisAdmin(admin.ModelAdmin):
    list_display = ["title", "method", "status", "created_at"]

@admin.register(ExportJob)
class ExportJobAdmin(admin.ModelAdmin):
    list_display = ["source_type", "format", "status", "created_at"]
    list_filter = ["format", "status"]

@admin.register(ExportTemplate)
class ExportTemplateAdmin(admin.ModelAdmin):
    list_display = ["name", "format", "is_active"]

@admin.register(ReportTemplate)
class ReportTemplateAdmin(admin.ModelAdmin):
    list_display = ["name", "template_type", "format", "orientation"]

@admin.register(ReportSchedule)
class ReportScheduleAdmin(admin.ModelAdmin):
    list_display = ["name", "template", "is_active", "next_run_at"]

@admin.register(ShareLink)
class ShareLinkAdmin(admin.ModelAdmin):
    list_display = ["source_type", "source_id", "permissions", "expires_at", "is_active"]
