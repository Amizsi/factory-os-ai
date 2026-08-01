
from rest_framework import serializers
from .models import KPIDefinition, KPIInstance, KPIHistory, KPITarget


class KPIDefinitionSerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(source="get_category_display", read_only=True)
    class Meta: model = KPIDefinition; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class KPIInstanceSerializer(serializers.ModelSerializer):
    kpi_name = serializers.CharField(source="kpi_definition.name", read_only=True)
    kpi_code = serializers.CharField(source="kpi_definition.code", read_only=True)
    unit = serializers.CharField(source="kpi_definition.unit", read_only=True)
    class Meta: model = KPIInstance; fields = "__all__"; read_only_fields = ["tenant", "calculated_at"]


class KPITargetSerializer(serializers.ModelSerializer):
    class Meta: model = KPITarget; fields = "__all__"; read_only_fields = ["tenant"]
