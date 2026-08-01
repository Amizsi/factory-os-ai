
from rest_framework import serializers
from .models import PLC, Tag, TagGroup, DiscoveryLog, Alarm, PLCProtocol


class TagGroupSerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()

    class Meta:
        model = TagGroup
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]

    def get_children(self, obj):
        return TagGroupSerializer(obj.children.all(), many=True).data


class TagSerializer(serializers.ModelSerializer):
    plc_name = serializers.CharField(source="plc.name", read_only=True)
    group_name = serializers.CharField(source="group.name", read_only=True)

    class Meta:
        model = Tag
        fields = "__all__"
        read_only_fields = ["tenant", "current_value", "current_quality", "last_change_at", "last_updated_at"]


class TagHistorySerializer(serializers.Serializer):
    time = serializers.DateTimeField()
    value = serializers.CharField()
    quality = serializers.CharField()
    source = serializers.CharField()


class PLCListSerializer(serializers.ModelSerializer):
    class Meta:
        model = PLC
        fields = ["id", "name", "code", "brand", "connection_status", "is_active", "tag_count", "quality_score", "heartbeat_at", "last_seen_at", "created_at"]


class PLCDetailSerializer(serializers.ModelSerializer):
    tags = TagSerializer(many=True, read_only=True)
    tag_groups = TagGroupSerializer(many=True, read_only=True)

    class Meta:
        model = PLC
        fields = "__all__"
        read_only_fields = ["tenant", "connection_status", "heartbeat_at", "last_seen_at", "tag_count", "quality_score", "created_at", "updated_at"]


class DiscoveryLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = DiscoveryLog
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]


class AlarmSerializer(serializers.ModelSerializer):
    tag_name = serializers.CharField(source="tag.name", read_only=True)
    plc_name = serializers.CharField(source="plc.name", read_only=True)

    class Meta:
        model = Alarm
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]


class AlarmAcknowledgeSerializer(serializers.Serializer):
    pass


class AlarmResolveSerializer(serializers.Serializer):
    resolved_at = serializers.DateTimeField(required=False)


class BulkTagReadSerializer(serializers.Serializer):
    tags = serializers.ListField(child=serializers.UUIDField())


class BulkTagCreateSerializer(serializers.Serializer):
    tags = TagSerializer(many=True)


class PLCTestSerializer(serializers.Serializer):
    ip_address = serializers.IPAddressField(required=False)
    port = serializers.IntegerField(required=False)
    protocol = serializers.ChoiceField(choices=PLCProtocol.choices, required=False)
