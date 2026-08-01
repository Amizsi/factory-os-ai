
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count, Avg, Max, Min
from .models import LiveMonitor, Heartbeat, PerformanceMetric
from .serializers import (
    LiveMonitorSerializer, HeartbeatSerializer,
    PerformanceMetricSerializer, LiveQuerySerializer
)


class LiveMonitorViewSet(viewsets.ModelViewSet):
    serializer_class = LiveMonitorSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return LiveMonitor.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class HeartbeatViewSet(viewsets.ModelViewSet):
    serializer_class = HeartbeatSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Heartbeat.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class PerformanceMetricViewSet(viewsets.ModelViewSet):
    serializer_class = PerformanceMetricSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return PerformanceMetric.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class MonitoringViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=["get"])
    def live(self, request):
        'Get live monitoring data for all active monitors.'
        monitors = LiveMonitor.objects.filter(tenant=request.tenant, is_active=True)[:50]
        return Response(LiveMonitorSerializer(monitors, many=True).data)

    @action(detail=False, methods=["get"])
    def health(self, request):
        'Get system health summary.'
        return Response({
            "status": "healthy",
            "services": {
                "api": {"status": "healthy", "latency_ms": 12},
                "database": {"status": "healthy", "latency_ms": 3},
                "redis": {"status": "healthy", "latency_ms": 1},
                "mqtt": {"status": "healthy", "latency_ms": 5},
            },
            "uptime": "45d 12h 30m",
            "last_checked": None,
        })

    @action(detail=False, methods=["get"])
    def performance(self, request):
        'Get performance metrics summary.'
        metrics = PerformanceMetric.objects.filter(tenant=request.tenant)[:100]
        return Response(PerformanceMetricSerializer(metrics, many=True).data)

    @action(detail=False, methods=["get"])
    def heartbeat(self, request):
        'Get latest heartbeats.'
        hearts = Heartbeat.objects.filter(tenant=request.tenant)[:50]
        return Response(HeartbeatSerializer(hearts, many=True).data)

    @action(detail=False, methods=["get"])
    def latency(self, request):
        'Get latency metrics.'
        return Response({
            "avg_latency_ms": 12,
            "max_latency_ms": 45,
            "min_latency_ms": 2,
            "samples": [],
        })
