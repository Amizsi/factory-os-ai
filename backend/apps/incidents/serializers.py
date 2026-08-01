from rest_framework import serializers
from .models import Incident, IncidentTimeline, IncidentAttachment, SLA


class IncidentListSerializer(serializers.ModelSerializer):
    priority_display = serializers.CharField(source="get_priority_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    category_display = serializers.CharField(source="get_category_display", read_only=True)
    assigned_to_name = serializers.CharField(source="assigned_to.get_full_name", read_only=True)

    class Meta:
        model = Incident
        fields = ["id", "title", "priority", "priority_display", "status", "status_display",
                  "category", "category_display", "assigned_to", "assigned_to_name",
                  "sla_deadline", "sla_breached", "created_at", "incident_at",
                  "estimated_cost", "downtime_minutes"]


class IncidentDetailSerializer(serializers.ModelSerializer):
    priority_display = serializers.CharField(source="get_priority_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    category_display = serializers.CharField(source="get_category_display", read_only=True)
    assigned_to_name = serializers.CharField(source="assigned_to.get_full_name", read_only=True)
    created_by_name = serializers.CharField(source="created_by.get_full_name", read_only=True)

    class Meta:
        model = Incident
        fields = "__all__"
        read_only_fields = ["tenant", "response_time_minutes", "resolution_time_minutes",
                           "sla_breached", "sla_breached_at", "created_at", "updated_at"]


class IncidentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Incident
        fields = "__all__"
        read_only_fields = ["tenant", "status", "response_time_minutes", "resolution_time_minutes",
                           "sla_breached", "sla_breached_at", "resolved_at", "closed_at",
                           "created_at", "updated_at"]


class IncidentTimelineSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.get_full_name", read_only=True)

    class Meta:
        model = IncidentTimeline
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]


class IncidentAttachmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = IncidentAttachment
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "file_size", "file_type"]


class SLASerializer(serializers.ModelSerializer):
    class Meta:
        model = SLA
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]
