
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.db.models import Sum, Count, Avg
from .models import Product, ProductCategory, Recipe, BOM, Material, MaterialBatch, WorkOrder, ProductionRecord, ProductionDowntime, QualityCheck
from .serializers import (
    ProductCategorySerializer, ProductSerializer, RecipeSerializer, BOMSerializer,
    MaterialSerializer, MaterialBatchSerializer, WorkOrderListSerializer, WorkOrderDetailSerializer,
    ProductionRecordSerializer, ProductionDowntimeSerializer, QualityCheckSerializer,
)


class ProductCategoryViewSet(viewsets.ModelViewSet):
    serializer_class = ProductCategorySerializer; permission_classes = [IsAuthenticated]
    def get_queryset(self): return ProductCategory.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["category", "product_type", "is_active"]; search_fields = ["name", "code"]
    def get_queryset(self): return Product.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class RecipeViewSet(viewsets.ModelViewSet):
    serializer_class = RecipeSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["product", "is_active"]
    def get_queryset(self): return Recipe.objects.filter(tenant=self.request.tenant).prefetch_related("materials")
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class BOMViewSet(viewsets.ModelViewSet):
    serializer_class = BOMSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["product", "is_active"]
    def get_queryset(self): return BOM.objects.filter(tenant=self.request.tenant).prefetch_related("materials")
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class MaterialViewSet(viewsets.ModelViewSet):
    serializer_class = MaterialSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["material_type", "is_active"]; search_fields = ["name", "code"]
    def get_queryset(self): return Material.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class MaterialBatchViewSet(viewsets.ModelViewSet):
    serializer_class = MaterialBatchSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["material", "status"]
    def get_queryset(self): return MaterialBatch.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class WorkOrderViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filterset_fields = ["status", "priority", "production_line", "product", "operator"]
    search_fields = ["code"]

    def get_serializer_class(self):
        if self.action == "list": return WorkOrderListSerializer
        return WorkOrderDetailSerializer

    def get_queryset(self):
        return WorkOrder.objects.filter(tenant=self.request.tenant).select_related("product", "production_line")

    def perform_create(self, s): s.save(tenant=self.request.tenant)

    @action(detail=True, methods=["post"])
    def start(self, request, pk=None):
        wo = self.get_object(); wo.status = "in_progress"; wo.actual_start = timezone.now(); wo.save()
        return Response(WorkOrderDetailSerializer(wo).data)

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        wo = self.get_object(); wo.status = "completed"; wo.actual_end = timezone.now(); wo.save()
        return Response(WorkOrderDetailSerializer(wo).data)

    @action(detail=True, methods=["post"])
    def hold(self, request, pk=None):
        wo = self.get_object(); wo.status = "hold"; wo.save()
        return Response(WorkOrderDetailSerializer(wo).data)


class ProductionRecordViewSet(viewsets.ModelViewSet):
    serializer_class = ProductionRecordSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["work_order", "machine", "employee", "shift_date"]
    def get_queryset(self): return ProductionRecord.objects.filter(tenant=self.request.tenant).select_related("work_order", "machine")
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class ProductionDowntimeViewSet(viewsets.ModelViewSet):
    serializer_class = ProductionDowntimeSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["machine", "line", "category"]
    def get_queryset(self): return ProductionDowntime.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class QualityCheckViewSet(viewsets.ModelViewSet):
    serializer_class = QualityCheckSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["work_order", "record", "inspector", "result"]
    def get_queryset(self): return QualityCheck.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)
