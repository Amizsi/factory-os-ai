from rest_framework import serializers
from .models import CAPARequest, CAPAAction, CAPAAttachment, CAPATimeline


class CAPAActionSerializer(serializers.ModelSerializer):
    assigned_to_name = serializers.CharField(source="assigned_to.get_full_name", read_only=True)

    class Meta:
        model = CAPAAction
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]


class CAPARequestListSerializer(serializers.ModelSerializer):
    capa_type_display = serializers.CharField(source="get_capa_type_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    priority_display = serializers.CharField(source="get_priority_display", read_only=True)
    assigned_to_name = serializers.CharField(source="assigned_to.get_full_name", read_only=True)

    class Meta:
        model = CAPARequest
        fields = ["id", "title", "capa_type", "capa_type_display", "status", "status_display",
                  "priority", "priority_display", "source", "assigned_to", "assigned_to_name",
                  "target_date", "is_effective", "created_at"]


class CAPARequestDetailSerializer(serializers.ModelSerializer):
    actions = CAPAActionSerializer(many=True, read_only=True)
    capa_type_display = serializers.CharField(source="get_capa_type_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = CAPARequest
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]


class CAPARequestCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CAPARequest
        fields = "__all__"
        read_only_fields = ["tenant", "status", "effectiveness_score", "is_effective",
                           "reviewed_at", "implemented_date", "verified_date", "closed_date",
                           "created_at", "updated_at"]


class CAPAAttachmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = CAPAAttachment
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]


class CAPATimelineSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.get_full_name", read_only=True)

    class Meta:
        model = CAPATimeline
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]
