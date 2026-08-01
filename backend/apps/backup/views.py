from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import BackupJob, BackupConfig
from apps.core.permissions import IsTenantAdmin

class BackupJobViewSet(viewsets.ModelViewSet):
    permission_classes = [IsTenantAdmin]
    def get_queryset(self):
        return BackupJob.objects.filter(tenant=self.request.tenant) if self.request.tenant else BackupJob.objects.none()
    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)
    @action(detail=True, methods=['post'])
    def restore(self, request, pk=None):
        job = self.get_object()
        # Would trigger actual restore
        return Response({'status': 'restore_initiated', 'backup_id': str(job.id)})

class BackupConfigViewSet(viewsets.ModelViewSet):
    serializer_class = type('BCS', (__import__('rest_framework').serializers.ModelSerializer,), 
        {'Meta': type('Meta', (), {'model': BackupConfig, 'fields': '__all__'})})
    permission_classes = [IsTenantAdmin]
    def get_queryset(self):
        return BackupConfig.objects.filter(tenant=self.request.tenant) if self.request.tenant else BackupConfig.objects.none()
    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)
