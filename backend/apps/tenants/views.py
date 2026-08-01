from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.shortcuts import get_object_or_404

from .models import Tenant
from .serializers import (
    TenantListSerializer, TenantDetailSerializer,
    TenantCreateSerializer, TenantUpdateSerializer,
    TenantSettingsSerializer,
)
from apps.core.permissions import IsSuperAdmin, IsTenantAdmin


class TenantViewSet(viewsets.ModelViewSet):
    """Multi-tenant Factory Management API."""
    
    queryset = Tenant.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'industry_type']
    search_fields = ['name', 'code', 'slug', 'domain']
    ordering_fields = ['name', 'created_at', 'status']
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.action == 'list':
            return TenantListSerializer
        elif self.action == 'create':
            return TenantCreateSerializer
        elif self.action in ('update', 'partial_update'):
            return TenantUpdateSerializer
        return TenantDetailSerializer

    def get_permissions(self):
        if self.action in ('create', 'destroy', 'suspend', 'archive'):
            return [IsSuperAdmin()]
        return [IsTenantAdmin()]

    def get_queryset(self):
        qs = Tenant.objects.all()
        user = self.request.user
        
        # Super admin sees all
        if user.is_super_admin:
            return qs
        
        # Regular users see only their tenants
        tenant_ids = user.tenant_users.values_list('tenant_id', flat=True)
        return qs.filter(id__in=tenant_ids)

    @action(detail=True, methods=['post'])
    def suspend(self, request, pk=None):
        """Suspend a factory."""
        tenant = self.get_object()
        tenant.status = Tenant.Status.SUSPENDED
        tenant.save(update_fields=['status'])
        return Response({'status': 'suspended'})

    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """Activate a factory."""
        tenant = self.get_object()
        tenant.status = Tenant.Status.ACTIVE
        tenant.save(update_fields=['status'])
        return Response({'status': 'activated'})

    @action(detail=True, methods=['post'])
    def archive(self, request, pk=None):
        """Archive a factory."""
        tenant = self.get_object()
        tenant.status = Tenant.Status.ARCHIVED
        tenant.save(update_fields=['status'])
        return Response({'status': 'archived'})

    @action(detail=True, methods=['get', 'patch'])
    def settings(self, request, pk=None):
        """Get or update factory settings."""
        tenant = self.get_object()
        if request.method == 'GET':
            return Response(tenant.get_settings())
        
        serializer = TenantSettingsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        current = tenant._settings or {}
        current.update(serializer.validated_data)
        tenant._settings = current
        tenant.save(update_fields=['_settings'])
        
        return Response(tenant.get_settings())

    @action(detail=True, methods=['get'])
    def stats(self, request, pk=None):
        """Get factory statistics."""
        tenant = self.get_object()
        from django.db.models import Count
        from apps.accounts.models import TenantUser
        from apps.audit.models import AuditLog
        
        user_count = TenantUser.objects.filter(tenant=tenant).count()
        admin_count = TenantUser.objects.filter(
            tenant=tenant,
            role__code__in=['factory_owner', 'factory_admin']
        ).count()
        log_count = AuditLog.objects.filter(tenant=tenant).count()
        
        return Response({
            'user_count': user_count,
            'admin_count': admin_count,
            'log_count': log_count,
            'status': tenant.status,
        })
