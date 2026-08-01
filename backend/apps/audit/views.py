from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import AuditLog, ActivityLog, SecurityLog
from apps.core.permissions import IsSuperAdmin


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """Audit log viewer."""
    queryset = AuditLog.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['action', 'method', 'status_code', 'tenant']
    search_fields = ['resource', 'action', 'ip_address']
    ordering_fields = ['created_at', 'duration_ms']
    ordering = ['-created_at']
    permission_classes = [IsSuperAdmin]


class ActivityLogViewSet(viewsets.ReadOnlyModelViewSet):
    """Activity log viewer."""
    queryset = ActivityLog.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['activity_type', 'tenant']
    search_fields = ['title', 'description']
    ordering = ['-created_at']
    permission_classes = [IsSuperAdmin]


class SecurityLogViewSet(viewsets.ReadOnlyModelViewSet):
    """Security log viewer."""
    queryset = SecurityLog.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['level', 'event_type', 'tenant']
    search_fields = ['message', 'ip_address']
    ordering = ['-created_at']
    permission_classes = [IsSuperAdmin]
