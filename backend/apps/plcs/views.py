
import json
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q, Count, Avg
from apps.core.permissions import IsTenantAdmin, IsTenantManager, ReadOnly
from .models import PLC, Tag, TagGroup, DiscoveryLog, Alarm
from .serializers import (
    PLCListSerializer, PLCDetailSerializer, TagSerializer, TagGroupSerializer,
    DiscoveryLogSerializer, AlarmSerializer, AlarmAcknowledgeSerializer,
    AlarmResolveSerializer, BulkTagReadSerializer, BulkTagCreateSerializer,
    PLCTestSerializer,
)


class TagGroupViewSet(viewsets.ModelViewSet):
    serializer_class = TagGroupSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return TagGroup.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class TagViewSet(viewsets.ModelViewSet):
    serializer_class = TagSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["plc", "group", "data_type", "category", "is_virtual", "current_quality"]
    search_fields = ["name", "display_name", "description", "address"]

    def get_queryset(self):
        qs = Tag.objects.filter(tenant=self.request.tenant)
        plc_id = self.request.query_params.get("plc")
        if plc_id:
            qs = qs.filter(plc_id=plc_id)
        return qs.select_related("plc", "group")

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)

    @action(detail=True, methods=["get"])
    def history(self, request, pk=None):
        tag = self.get_object()
        limit = int(request.query_params.get("limit", 100))
        since = request.query_params.get("since")
        until = request.query_params.get("until")

        # Query from TagHistory model (TimescaleDB hypertable)
        qs = TagHistory.objects.filter(tag=tag)
        if since:
            qs = qs.filter(time__gte=since)
        if until:
            qs = qs.filter(time__lte=until)
        qs = qs.order_by("-time")[:limit]

        from .serializers import TagHistorySerializer
        return Response(TagHistorySerializer(qs, many=True).data)

    @action(detail=True, methods=["post"])
    def write(self, request, pk=None):
        tag = self.get_object()
        value = request.data.get("value")
        if value is None:
            return Response({"error": "value is required"}, status=400)
        tag.current_value = str(value)
        tag.last_change_at = timezone.now()
        tag.save()
        return Response({"status": "ok", "value": tag.current_value})

    @action(detail=False, methods=["post"])
    def bulk_read(self, request):
        serializer = BulkTagReadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tags = Tag.objects.filter(id__in=serializer.validated_data["tags"], tenant=request.tenant)
        return Response({
            str(t.id): {"value": t.current_value, "quality": t.current_quality, "time": t.last_updated_at}
            for t in tags
        })


class PLCViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filterset_fields = ["brand", "protocol", "connection_status", "is_active"]
    search_fields = ["name", "code", "description"]

    def get_serializer_class(self):
        if self.action == "list":
            return PLCListSerializer
        return PLCDetailSerializer

    def get_queryset(self):
        return PLC.objects.filter(tenant=self.request.tenant).prefetch_related("tags", "tag_groups")

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def scan(self, request, pk=None):
        plc = self.get_object()
        # Trigger auto-scan (async task would be better)
        plc.auto_scan = True
        plc.save()
        return Response({"status": "scan_triggered", "plc": plc.code})

    @action(detail=True, methods=["post"])
    def discover(self, request, pk=None):
        plc = self.get_object()
        plc.auto_discovery = True
        plc.save()
        return Response({"status": "discovery_triggered", "plc": plc.code})

    @action(detail=True, methods=["post"])
    def test(self, request, pk=None):
        plc = self.get_object()
        # Mock test
        plc.last_seen_at = timezone.now()
        plc.connection_status = "online"
        plc.save()
        return Response({"status": "ok", "latency_ms": 12, "connection": plc.connection_status})

    @action(detail=True, methods=["get"])
    def status(self, request, pk=None):
        plc = self.get_object()
        return Response({
            "id": plc.id, "code": plc.code, "connection_status": plc.connection_status,
            "is_active": plc.is_active, "heartbeat_at": plc.heartbeat_at,
            "last_seen_at": plc.last_seen_at, "tag_count": plc.tag_count,
            "quality_score": float(plc.quality_score) if plc.quality_score else None,
        })

    @action(detail=True, methods=["get"])
    def tags(self, request, pk=None):
        plc = self.get_object()
        tags = Tag.objects.filter(plc=plc, tenant=request.tenant)
        serializer = TagSerializer(tags, many=True)
        return Response(serializer.data)


class AlarmViewSet(viewsets.ModelViewSet):
    serializer_class = AlarmSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["plc", "tag", "priority", "status", "alarm_type"]
    search_fields = ["message"]

    def get_queryset(self):
        return Alarm.objects.filter(tenant=self.request.tenant).select_related("tag", "plc")

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)

    @action(detail=True, methods=["post"])
    def acknowledge(self, request, pk=None):
        alarm = self.get_object()
        alarm.status = AlarmStatus.ACKNOWLEDGED
        alarm.acknowledged_by = request.user
        alarm.acknowledged_at = timezone.now()
        alarm.save()
        return Response(AlarmSerializer(alarm).data)

    @action(detail=True, methods=["post"])
    def resolve(self, request, pk=None):
        alarm = self.get_object()
        alarm.status = AlarmStatus.RESOLVED
        alarm.resolved_by = request.user
        alarm.resolved_at = timezone.now()
        alarm.save()
        return Response(AlarmSerializer(alarm).data)


class DiscoveryLogViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = DiscoveryLogSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return DiscoveryLog.objects.filter(tenant=self.request.tenant)
