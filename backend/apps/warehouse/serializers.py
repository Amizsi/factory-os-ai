
from rest_framework import serializers
from .models import DataSource, Dataset, SavedQuery


class DataSourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataSource
        fields = "__all__"
        read_only_fields = ["tenant", "last_sync_at", "sync_status", "row_count", "size_bytes", "created_at", "updated_at"]


class DatasetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dataset
        fields = "__all__"
        read_only_fields = ["tenant", "version", "created_at", "updated_at"]


class DatasetListSerializer(serializers.ModelSerializer):
    source_name = serializers.CharField(source="source.name", read_only=True)

    class Meta:
        model = Dataset
        fields = ["id", "name", "dataset_type", "source_name", "is_published", "version", "created_at"]


class SavedQuerySerializer(serializers.ModelSerializer):
    class Meta:
        model = SavedQuery
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]


class QueryRequestSerializer(serializers.Serializer):
    dataset_id = serializers.UUIDField()
    dimensions = serializers.ListField(child=serializers.CharField(), required=False)
    measures = serializers.ListField(child=serializers.CharField(), required=False)
    filters = serializers.JSONField(required=False)
    sort = serializers.ListField(required=False)
    aggregations = serializers.ListField(required=False)
    limit = serializers.IntegerField(default=100)
    offset = serializers.IntegerField(default=0)
    pivot = serializers.JSONField(required=False)


class ExportRequestSerializer(serializers.Serializer):
    dataset_id = serializers.UUIDField()
    format = serializers.ChoiceField(choices=["csv", "xlsx", "json", "parquet"])
    filters = serializers.JSONField(required=False)
    columns = serializers.ListField(child=serializers.CharField(), required=False)
