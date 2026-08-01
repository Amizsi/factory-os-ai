from rest_framework import serializers, viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import Connection, Webhook, WebhookLog
from apps.core.permissions import IsTenantAdmin


class ConnectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Connection
        fields = '__all__'
        read_only_fields = ['tenant', 'created_by', 'created_at', 'updated_at']


class WebhookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Webhook
        fields = '__all__'
        read_only_fields = ['tenant', 'created_by', 'created_at', 'updated_at']


class WebhookLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = WebhookLog
        fields = '__all__'


class ConnectionViewSet(viewsets.ModelViewSet):
    serializer_class = ConnectionSerializer
    permission_classes = [IsTenantAdmin]

    def get_queryset(self):
        return Connection.objects.filter(tenant=self.request.tenant) if self.request.tenant else Connection.objects.none()

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    @action(detail=True, methods=['post'])
    def test(self, request, pk=None):
        conn = self.get_object()
        conn.last_test_at = timezone.now()
        conn.last_test_success = True  # Mock test
        conn.save()
        return Response({'status': 'ok', 'latency_ms': 45})


class WebhookViewSet(viewsets.ModelViewSet):
    serializer_class = WebhookSerializer
    permission_classes = [IsTenantAdmin]

    def get_queryset(self):
        return Webhook.objects.filter(tenant=self.request.tenant) if self.request.tenant else Webhook.objects.none()

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    @action(detail=True, methods=['get'])
    def logs(self, request, pk=None):
        webhook = self.get_object()
        logs = WebhookLog.objects.filter(webhook=webhook)[:50]
        return Response([{
            'id': str(l.id), 'event': l.event, 'success': l.success,
            'response_status': l.response_status, 'attempt': l.attempt,
            'created_at': l.created_at
        } for l in logs])
