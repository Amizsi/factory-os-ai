from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Notification, NotificationTemplate
from apps.core.permissions import IsTenantAdmin

class NotificationViewSet(viewsets.ModelViewSet):
    filter_backends = [filters.SearchFilter]
    search_fields = ['title', 'message']
    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)
    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True, read_at=__import__('django').utils.timezone.now())
        return Response({'status': 'all marked read'})
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        notif = self.get_object()
        notif.is_read = True
        notif.read_at = __import__('django').utils.timezone.now()
        notif.save()
        return Response({'status': 'read'})

class NotificationTemplateViewSet(viewsets.ModelViewSet):
    queryset = NotificationTemplate.objects.all()
    permission_classes = [IsTenantAdmin]
    def get_queryset(self):
        return NotificationTemplate.objects.filter(tenant=self.request.tenant) if self.request.tenant else NotificationTemplate.objects.none()
    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)
