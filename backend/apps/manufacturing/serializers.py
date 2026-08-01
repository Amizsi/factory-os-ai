
from rest_framework import serializers
from .models import Product, ProductCategory, Recipe, RecipeMaterial, BOM, BOMMaterial, Material, MaterialBatch, WorkOrder, ProductionRecord, ProductionDowntime, QualityCheck


class ProductCategorySerializer(serializers.ModelSerializer):
    class Meta: model = ProductCategory; fields = "__all__"; read_only_fields = ["tenant"]


class ProductSerializer(serializers.ModelSerializer):
    class Meta: model = Product; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class RecipeSerializer(serializers.ModelSerializer):
    class Meta: model = Recipe; fields = "__all__"; read_only_fields = ["tenant"]


class BOMSerializer(serializers.ModelSerializer):
    class Meta: model = BOM; fields = "__all__"; read_only_fields = ["tenant"]


class MaterialSerializer(serializers.ModelSerializer):
    class Meta: model = Material; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class MaterialBatchSerializer(serializers.ModelSerializer):
    class Meta: model = MaterialBatch; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class WorkOrderListSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    line_name = serializers.CharField(source="production_line.name", read_only=True)
    class Meta: model = WorkOrder; fields = ["id", "code", "product_name", "quantity", "priority", "status", "line_name", "scheduled_start", "scheduled_end", "quantity_produced"]


class WorkOrderDetailSerializer(serializers.ModelSerializer):
    class Meta: model = WorkOrder; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class ProductionRecordSerializer(serializers.ModelSerializer):
    class Meta: model = ProductionRecord; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class ProductionDowntimeSerializer(serializers.ModelSerializer):
    class Meta: model = ProductionDowntime; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class QualityCheckSerializer(serializers.ModelSerializer):
    class Meta: model = QualityCheck; fields = "__all__"; read_only_fields = ["tenant", "checked_at"]
