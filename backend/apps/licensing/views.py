from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone

from .models import Plan, License, FeatureFlag, TenantFeatureOverride
from .serializers import (
    PlanSerializer, LicenseSerializer, FeatureFlagSerializer,
    TenantFeatureOverrideSerializer, LicenseValidationSerializer,
)
from apps.core.permissions import IsSuperAdmin, IsTenantAdmin


class PlanViewSet(viewsets.ModelViewSet):
    """Plan management API."""
    queryset = Plan.objects.filter(is_active=True)
    serializer_class = PlanSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'code']
    permission_classes = [IsSuperAdmin]


class LicenseViewSet(viewsets.ModelViewSet):
    """License management API."""
    serializer_class = LicenseSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['status', 'is_trial']

    def get_queryset(self):
        user = self.request.user
        if user.is_super_admin:
            return License.objects.all()
        tenant_ids = user.tenant_users.values_list('tenant_id', flat=True)
        return License.objects.filter(tenant_id__in=tenant_ids)

    @action(detail=True, methods=['post'])
    def validate(self, request, pk=None):
        license = self.get_object()
        return Response({
            'is_valid': license.is_valid,
            'status': license.status,
            'days_remaining': license.days_remaining,
            'message': 'لایسنس معتبر است' if license.is_valid else 'لایسنس منقضی شده است',
            'features': license.plan.features if license.plan else {},
        })

    @action(detail=True, methods=['post'])
    def renew(self, request, pk=None):
        license = self.get_object()
        days = request.data.get('days', 365)
        license.end_date = license.end_date + timezone.timedelta(days=days)
        license.status = License.LicenseStatus.ACTIVE
        license.save()
        return Response(LicenseSerializer(license).data)

    @action(detail=True, methods=['post'])
    def upgrade(self, request, pk=None):
        license = self.get_object()
        plan_id = request.data.get('plan_id')
        from .models import Plan
        license.plan = Plan.objects.get(id=plan_id)
        license.save()
        return Response(LicenseSerializer(license).data)


class FeatureFlagViewSet(viewsets.ModelViewSet):
    """Feature flag management API."""
    queryset = FeatureFlag.objects.all()
    serializer_class = FeatureFlagSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['module', 'category', 'default_status']
    search_fields = ['name', 'code']
    permission_classes = [IsSuperAdmin]

    @action(detail=True, methods=['get'])
    def check(self, request, pk=None):
        """Check if feature is enabled for current tenant."""
        feature = self.get_object()
        tenant = request.tenant
        
        if not tenant:
            return Response({'enabled': False, 'status': 'no_tenant'})
        
        # Check tenant-specific override first
        override = TenantFeatureOverride.objects.filter(
            tenant=tenant, feature=feature
        ).first()
        
        if override:
            status = override.status
        else:
            status = feature.default_status
        
        # Check if expired
        if override and override.expires_at and timezone.now() > override.expires_at:
            status = feature.default_status
        
        return Response({
            'enabled': status in ['active', 'beta', 'preview'],
            'status': status,
            'feature_code': feature.code,
        })


class TenantFeatureOverrideViewSet(viewsets.ModelViewSet):
    """Per-tenant feature override API."""
    serializer_class = TenantFeatureOverrideSerializer
    permission_classes = [IsSuperAdmin]

    def get_queryset(self):
        tenant_id = self.kwargs.get('tenant_pk')
        return TenantFeatureOverride.objects.filter(tenant_id=tenant_id)
