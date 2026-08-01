from rest_framework import serializers
from .models import AlarmRule, AlarmEvent, AlarmEscalation, AlarmShelve, LockScreenSession


class AlarmRuleSerializer(serializers.ModelSerializer):
    severity_display = serializers.CharField(source="get_severity_display", read_only=True)
    category_display = serializers.CharField(source="get_category_display", read_only=True)
    source_display = serializers.CharField(source="get_source_display", read_only=True)

    class Meta:
        model = AlarmRule
        fields = "__all__"
        read_only_fields = ["tenant", "version", "last_triggered_at", "trigger_count", "created_at", "updated_at"]


class AlarmRuleListSerializer(serializers.ModelSerializer):
    severity_display = serializers.CharField(source="get_severity_display", read_only=True)
    event_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = AlarmRule
        fields = ["id", "name", "code", "severity", "severity_display", "category", "source", "is_active",
                  "last_triggered_at", "trigger_count", "event_count", "priority", "created_at"]


class AlarmEventSerializer(serializers.ModelSerializer):
    rule_name = serializers.CharField(source="rule.name", read_only=True)
    severity_display = serializers.CharField(source="get_severity_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = AlarmEvent
        fields = "__all__"
        read_only_fields = ["tenant", "fired_at", "duration_seconds"]


class AlarmEventAcknowledgeSerializer(serializers.Serializer):
    note = serializers.CharField(required=False, allow_blank=True)


class AlarmEventResolveSerializer(serializers.Serializer):
    note = serializers.CharField(required=False, allow_blank=True)


class AlarmEscalationSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlarmEscalation
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]


class AlarmShelveSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlarmShelve
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]


class LockScreenSessionSerializer(serializers.ModelSerializer):
    alarm_event_message = serializers.CharField(source="alarm_event.message", read_only=True)

    class Meta:
        model = LockScreenSession
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]


class LockScreenResolveSerializer(serializers.Serializer):
    photo_url = serializers.URLField(required=False, allow_blank=True)
    signature_url = serializers.URLField(required=False, allow_blank=True)
    supervisor_id = serializers.UUIDField(required=False)
    qr_scanned = serializers.BooleanField(required=False)
    note = serializers.CharField(required=False, allow_blank=True)
