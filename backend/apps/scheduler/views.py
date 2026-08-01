from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import ScheduledTask, TaskExecution
from apps.core.permissions import IsTenantAdmin

class ScheduledTaskViewSet(viewsets.ModelViewSet):
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'task_type']
    permission_classes = [IsTenantAdmin]
    def get_queryset(self):
        return ScheduledTask.objects.filter(tenant=self.request.tenant) if self.request.tenant else ScheduledTask.objects.none()
    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)
    @action(detail=True, methods=['post'])
    def pause(self, request, pk=None):
        task = self.get_object()
        task.status = 'paused'; task.save()
        return Response({'status': 'paused'})
    @action(detail=True, methods=['post'])
    def resume(self, request, pk=None):
        task = self.get_object()
        task.status = 'active'; task.save()
        return Response({'status': 'resumed'})
    @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        task = self.get_object()
        executions = TaskExecution.objects.filter(task=task)[:50]
        return Response([{
            'id': str(e.id), 'status': e.status, 'started_at': e.started_at,
            'duration_ms': e.duration_ms, 'error_message': e.error_message,
            'attempt': e.attempt
        } for e in executions])
