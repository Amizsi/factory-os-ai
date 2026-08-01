
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Chart, ChartType
from .serializers import (
    ChartSerializer, ChartListSerializer,
    ChartRenderSerializer, ChartExportSerializer
)


class ChartViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    search_fields = ["name", "description"]

    def get_serializer_class(self):
        if self.action == "list":
            return ChartListSerializer
        return ChartSerializer

    def get_queryset(self):
        return Chart.objects.filter(tenant=self.request.tenant).select_related("dataset")

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    @action(detail=False, methods=["post"])
    def render(self, request):
        serializer = ChartRenderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Mock chart rendering - returns ECharts config
        return Response({
            "type": serializer.validated_data["chart_type"],
            "data": [],
            "config": serializer.validated_data.get("config", {}),
        })

    @action(detail=True, methods=["post"])
    def export(self, request, pk=None):
        chart = self.get_object()
        serializer = ChartExportSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response({
            "status": "export_queued",
            "format": serializer.validated_data["format"],
            "url": f"/exports/charts/{chart.id}.{serializer.validated_data['format']}",
        })

    @action(detail=False, methods=["get"])
    def types(self, request):
        return Response({k: v for k, v in ChartType.choices})

    @action(detail=True, methods=["post"])
    def embed(self, request, pk=None):
        chart = self.get_object()
        return Response({
            "html": f'<iframe src="/embed/chart/{chart.id}" width="100%" height="400" frameborder="0"></iframe>',
            "url": f"/embed/chart/{chart.id}",
        })
