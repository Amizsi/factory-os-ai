
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Analysis, AnalysisBookmark
from .serializers import (
    AnalysisSerializer, AnalysisListSerializer,
    PivotQuerySerializer, AggregationQuerySerializer, DrillDownSerializer
)


class AnalysisViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    search_fields = ["name", "description"]

    def get_serializer_class(self):
        if self.action == "list":
            return AnalysisListSerializer
        return AnalysisSerializer

    def get_queryset(self):
        return Analysis.objects.filter(tenant=self.request.tenant).select_related("dataset")

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    @action(detail=False, methods=["post"])
    def pivot(self, request):
        serializer = PivotQuerySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Mock pivot result
        return Response({
            "columns": serializer.validated_data.get("columns", []),
            "rows": serializer.validated_data.get("rows", []),
            "data": [],
            "totals": {},
        })

    @action(detail=False, methods=["post"])
    def aggregate(self, request):
        serializer = AggregationQuerySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response({"groups": [], "measures": {}})

    @action(detail=False, methods=["post"])
    def drill_down(self, request):
        serializer = DrillDownSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response({"dimension": serializer.validated_data["dimension"], "data": []})

    @action(detail=False, methods=["post"])
    def timeseries(self, request):
        return Response({"timestamps": [], "series": []})
