from django.contrib import admin
from .models import CAPARequest, CAPAAction, CAPAAttachment, CAPATimeline


@admin.register(CAPARequest)
class CAPARequestAdmin(admin.ModelAdmin):
    list_display = ["title", "capa_type", "status", "priority", "source", "assigned_to", "is_effective", "created_at"]
    list_filter = ["capa_type", "status", "priority", "source", "is_effective"]


@admin.register(CAPAAction)
class CAPAActionAdmin(admin.ModelAdmin):
    list_display = ["capa", "title", "status", "assigned_to", "due_date"]
    list_filter = ["status"]


@admin.register(CAPAAttachment)
class CAPAAttachmentAdmin(admin.ModelAdmin):
    list_display = ["capa", "file_name", "file_size", "uploaded_by", "created_at"]


@admin.register(CAPATimeline)
class CAPATimelineAdmin(admin.ModelAdmin):
    list_display = ["capa", "action", "user", "created_at"]
