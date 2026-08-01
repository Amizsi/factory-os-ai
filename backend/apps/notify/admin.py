from django.contrib import admin
from .models import NotificationTemplate, NotificationChannel, NotificationDispatch, NotificationRule, Subscriber


@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "is_active"]
    list_filter = ["is_active"]


@admin.register(NotificationChannel)
class NotificationChannelAdmin(admin.ModelAdmin):
    list_display = ["name", "channel_type", "is_active", "priority"]
    list_filter = ["channel_type", "is_active"]


@admin.register(NotificationDispatch)
class NotificationDispatchAdmin(admin.ModelAdmin):
    list_display = ["subject", "channel", "status", "priority", "recipient_display", "created_at"]
    list_filter = ["status", "priority"]


@admin.register(NotificationRule)
class NotificationRuleAdmin(admin.ModelAdmin):
    list_display = ["name", "event_type", "is_active", "priority"]
    list_filter = ["event_type", "is_active"]


@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display = ["user", "email", "is_active", "shift"]
    list_filter = ["is_active"]
