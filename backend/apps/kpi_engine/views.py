
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Avg, Max, Min
from .models import KPIDefinition, KPIInstance, KPIHistory, KPITarget
from .serializers import KPIDefinitionSerializer, KPIInstanceSerializer, KPITargetSerializer


class KPIDefinitionViewSet(viewsets.ModelViewSet):
    serializer_class = KPIDefinitionSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["category", "is_active", "is_builtin"]; search_fields = ["name", "code"]
    def get_queryset(self): return KPIDefinition.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class KPIInstanceViewSet(viewsets.ModelViewSet):
    serializer_class = KPIInstanceSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["kpi_definition", "entity_type", "entity_id"]
    def get_queryset(self):
        return KPIInstance.objects.filter(tenant=self.request.tenant).select_related("kpi_definition")

    @action(detail=True, methods=["get"])
    def history(self, request, pk=None):
        instance = self.get_object()
        limit = int(request.query_params.get("limit", 100))
        qs = KPIHistory.objects.filter(instance=instance).order_by("-time")[:limit]
        return Response([{"time": h.time.isoformat(), "value": h.value} for h in qs])

    @action(detail=False, methods=["get"])
    def dashboard(self, request):
        tenant = request.tenant
        entity_type = request.query_params.get("entity_type", "production_line")
        entity_id = request.query_params.get("entity_id")
        qs = KPIInstance.objects.filter(tenant=tenant, entity_type=entity_type)
        if entity_id: qs = qs.filter(entity_id=entity_id)
        return Response(KPIInstanceSerializer(qs.select_related("kpi_definition"), many=True).data)


class KPITargetViewSet(viewsets.ModelViewSet):
    serializer_class = KPITargetSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["kpi_definition", "entity_type", "entity_id"]
    def get_queryset(self): return KPITarget.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)
