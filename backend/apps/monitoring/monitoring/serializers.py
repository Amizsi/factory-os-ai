
from rest_framework import serializers
from .models import LiveMonitor, Heartbeat, PerformanceMetric


class LiveMonitorSerializer(serializers.ModelSerializer):
    class Meta:
        model = LiveMonitor
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]


class HeartbeatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Heartbeat
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]


class PerformanceMetricSerializer(serializers.ModelSerializer):
    class Meta:
        model = PerformanceMetric
        fields = "__all__"
        read_only_fields = ["tenant", "recorded_at"]


class LiveQuerySerializer(serializers.Serializer):
    monitor_types = serializers.ListField(child=serializers.CharField(), required=False)
    limit = serializers.IntegerField(default=50)
