
from rest_framework import serializers
from .models import Company, FactorySite, Building, Floor, Department, Section, ProductionHall


class CompanySerializer(serializers.ModelSerializer):
    class Meta: model = Company; fields = "__all__"; read_only_fields = ["tenant", "created_at", "updated_at"]


class FactorySiteSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source="company.name", read_only=True)
    class Meta: model = FactorySite; fields = "__all__"; read_only_fields = ["tenant", "created_at", "updated_at"]


class BuildingSerializer(serializers.ModelSerializer):
    class Meta: model = Building; fields = "__all__"; read_only_fields = ["tenant", "created_at", "updated_at"]


class FloorSerializer(serializers.ModelSerializer):
    class Meta: model = Floor; fields = "__all__"; read_only_fields = ["tenant", "created_at", "updated_at"]


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta: model = Department; fields = "__all__"; read_only_fields = ["tenant", "created_at", "updated_at"]


class SectionSerializer(serializers.ModelSerializer):
    class Meta: model = Section; fields = "__all__"; read_only_fields = ["tenant", "created_at", "updated_at"]


class ProductionHallSerializer(serializers.ModelSerializer):
    class Meta: model = ProductionHall; fields = "__all__"; read_only_fields = ["tenant", "created_at", "updated_at"]


class OrgTreeSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    type = serializers.CharField()
    name = serializers.CharField()
    code = serializers.CharField()
    children = serializers.ListField(child=serializers.DictField(), default=[])
