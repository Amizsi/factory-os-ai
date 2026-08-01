from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import HealthCheck, ServerMetric
class HealthCheckViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = HealthCheck.objects.all()
    @action(detail=False, methods=['get'])
    def live(self, request):
        return Response({'status': 'ok', 'timestamp': timezone.now()})
    @action(detail=False, methods=['get'])
    def ready(self, request):
        from django.db import connection
        connection.ensure_connection()
        return Response({'status': 'ok', 'checks': {'database': 'ok'}})
    @action(detail=False, methods=['get'])
    def all(self, request):
        checks = HealthCheck.objects.filter(checked_at__gte=timezone.now()-timezone.timedelta(minutes=5))
        return Response({c.service: {'status': c.status, 'latency_ms': c.latency_ms} for c in checks})
class MetricViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ServerMetric.objects.all()
    def list(self, request):
        return Response({'metrics': 'endpoint available'})
