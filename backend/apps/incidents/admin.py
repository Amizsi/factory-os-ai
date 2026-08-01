from django.contrib import admin
from .models import Incident, IncidentTimeline, IncidentAttachment, SLA


@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = ["title", "priority", "status", "category", "assigned_to", "sla_breached", "created_at"]
    list_filter = ["priority", "status", "category", "sla_breached"]


@admin.register(IncidentTimeline)
class IncidentTimelineAdmin(admin.ModelAdmin):
    list_display = ["incident", "action", "user", "created_at"]


@admin.register(IncidentAttachment)
class IncidentAttachmentAdmin(admin.ModelAdmin):
    list_display = ["incident", "file_name", "file_size", "uploaded_by", "created_at"]


@admin.register(SLA)
class SLAAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "category", "priority", "response_time_minutes", "is_active"]
