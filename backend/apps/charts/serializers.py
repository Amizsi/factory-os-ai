
from rest_framework import serializers
from .models import Chart, ChartType


class ChartSerializer(serializers.ModelSerializer):
    dataset_name = serializers.CharField(source="dataset.name", read_only=True)
    created_by_name = serializers.CharField(source="created_by.full_name", read_only=True)

    class Meta:
        model = Chart
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]


class ChartListSerializer(serializers.ModelSerializer):
    dataset_name = serializers.CharField(source="dataset.name", read_only=True)

    class Meta:
        model = Chart
        fields = ["id", "name", "chart_type", "dataset_name", "is_pinned", "auto_refresh", "updated_at"]


class ChartRenderSerializer(serializers.Serializer):
    dataset_id = serializers.UUIDField()
    chart_type = serializers.ChoiceField(choices=ChartType.choices)
    dimensions = serializers.ListField(child=serializers.CharField())
    measures = serializers.ListField(child=serializers.DictField())
    filters = serializers.JSONField(required=False)
    config = serializers.JSONField(required=False)


class ChartExportSerializer(serializers.Serializer):
    chart_id = serializers.UUIDField()
    format = serializers.ChoiceField(choices=["png", "svg", "jpg"])
    width = serializers.IntegerField(default=1200)
    height = serializers.IntegerField(default=800)
