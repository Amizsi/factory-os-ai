from django.contrib import admin
from .models import AlarmRule, AlarmEvent, AlarmEscalation, AlarmShelve, LockScreenSession


@admin.register(AlarmRule)
class AlarmRuleAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "severity", "category", "source", "is_active", "priority", "trigger_count"]
    list_filter = ["severity", "category", "source", "is_active"]


@admin.register(AlarmEvent)
class AlarmEventAdmin(admin.ModelAdmin):
    list_display = ["message", "severity", "status", "source", "fired_at"]
    list_filter = ["severity", "status", "source"]


@admin.register(AlarmEscalation)
class AlarmEscalationAdmin(admin.ModelAdmin):
    list_display = ["rule", "level", "name", "timeout_seconds"]


@admin.register(AlarmShelve)
class AlarmShelveAdmin(admin.ModelAdmin):
    list_display = ["rule", "shelved_by", "expires_at", "is_active"]


@admin.register(LockScreenSession)
class LockScreenSessionAdmin(admin.ModelAdmin):
    list_display = ["user", "module", "scope", "is_resolved", "created_at"]
