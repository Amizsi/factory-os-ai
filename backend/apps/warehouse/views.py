
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from .models import DataSource, Dataset, SavedQuery
from .serializers import (
    DataSourceSerializer, DatasetSerializer, DatasetListSerializer,
    SavedQuerySerializer, QueryRequestSerializer, ExportRequestSerializer
)


class DataSourceViewSet(viewsets.ModelViewSet):
    serializer_class = DataSourceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return DataSource.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class DatasetViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    search_fields = ["name", "description"]

    def get_serializer_class(self):
        if self.action == "list":
            return DatasetListSerializer
        return DatasetSerializer

    def get_queryset(self):
        return Dataset.objects.filter(tenant=self.request.tenant).select_related("source")

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def query(self, request, pk=None):
        dataset = self.get_object()
        serializer = QueryRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Mock query execution - in production this runs against DuckDB/PostgreSQL
        return Response({
            "dataset": dataset.name,
            "columns": dataset.columns,
            "rows": [],
            "total": 0,
            "query": serializer.validated_data,
        })

    @action(detail=True, methods=["post"])
    def export(self, request, pk=None):
        dataset = self.get_object()
        serializer = ExportRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Mock export
        return Response({
            "status": "export_initiated",
            "format": serializer.validated_data["format"],
            "dataset": dataset.name,
            "url": f"/exports/{dataset.id}.{serializer.validated_data['format']}",
        })

    @action(detail=True, methods=["get"])
    def schema(self, request, pk=None):
        dataset = self.get_object()
        return Response({
            "dataset": dataset.name,
            "columns": dataset.columns,
            "row_count": 0,
        })


class SavedQueryViewSet(viewsets.ModelViewSet):
    serializer_class = SavedQuerySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return SavedQuery.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)
