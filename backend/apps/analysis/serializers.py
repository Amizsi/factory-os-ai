
from rest_framework import serializers
from .models import Analysis, AnalysisBookmark


class AnalysisSerializer(serializers.ModelSerializer):
    dataset_name = serializers.CharField(source="dataset.name", read_only=True)
    created_by_name = serializers.CharField(source="created_by.full_name", read_only=True)

    class Meta:
        model = Analysis
        fields = "__all__"
        read_only_fields = ["tenant", "version", "created_at", "updated_at"]


class AnalysisListSerializer(serializers.ModelSerializer):
    dataset_name = serializers.CharField(source="dataset.name", read_only=True)

    class Meta:
        model = Analysis
        fields = ["id", "name", "analysis_type", "dataset_name", "is_pinned", "is_public", "version", "updated_at"]


class PivotQuerySerializer(serializers.Serializer):
    dataset_id = serializers.UUIDField()
    rows = serializers.ListField(child=serializers.CharField())
    columns = serializers.ListField(child=serializers.CharField(), required=False)
    values = serializers.ListField(child=serializers.DictField())
    filters = serializers.JSONField(required=False)
    aggregations = serializers.ListField(child=serializers.CharField(), required=False)
    limit = serializers.IntegerField(default=1000)


class AggregationQuerySerializer(serializers.Serializer):
    dataset_id = serializers.UUIDField()
    group_by = serializers.ListField(child=serializers.CharField())
    measures = serializers.ListField(child=serializers.DictField())
    filters = serializers.JSONField(required=False)
    having = serializers.JSONField(required=False)


class DrillDownSerializer(serializers.Serializer):
    dataset_id = serializers.UUIDField()
    dimension = serializers.CharField()
    value = serializers.CharField()
    measures = serializers.ListField(child=serializers.CharField())
