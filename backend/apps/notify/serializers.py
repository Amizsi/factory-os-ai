from rest_framework import serializers
from .models import NotificationTemplate, NotificationChannel, NotificationDispatch, NotificationRule, Subscriber


class NotificationTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationTemplate
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]


class NotificationChannelSerializer(serializers.ModelSerializer):
    channel_type_display = serializers.CharField(source="get_channel_type_display", read_only=True)

    class Meta:
        model = NotificationChannel
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]


class NotificationDispatchSerializer(serializers.ModelSerializer):
    channel_type = serializers.CharField(source="channel.channel_type", read_only=True)
    channel_name = serializers.CharField(source="channel.name", read_only=True)
    template_name = serializers.CharField(source="template.name", read_only=True)

    class Meta:
        model = NotificationDispatch
        fields = "__all__"
        read_only_fields = ["tenant", "sent_at", "delivered_at", "read_at",
                           "error_message", "retry_count", "created_at"]


class NotificationDispatchCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationDispatch
        fields = "__all__"
        read_only_fields = ["tenant", "status", "sent_at", "delivered_at", "read_at",
                           "error_message", "retry_count", "created_at"]


class NotificationRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationRule
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]


class SubscriberSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.get_full_name", read_only=True)

    class Meta:
        model = Subscriber
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]
