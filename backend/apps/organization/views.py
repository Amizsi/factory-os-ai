from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import OrganizationalUnit, Position
from .serializers import (
    OrganizationalUnitSerializer, OrganizationalUnitTreeSerializer,
    PositionSerializer,
)

from apps.core.permissions import IsTenantAdmin


class OrganizationalUnitViewSet(viewsets.ModelViewSet):
    """Organization tree management API."""
    serializer_class = OrganizationalUnitSerializer
    permission_classes = [IsTenantAdmin]

    def get_queryset(self):
        tenant = self.request.tenant
        if tenant:
            return OrganizationalUnit.objects.filter(tenant=tenant)
        return OrganizationalUnit.objects.none()

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)

    @action(detail=False, methods=['get'])
    def tree(self, request):
        tenant = request.tenant
        if not tenant:
            return Response([])
        
        roots = OrganizationalUnit.objects.filter(
            tenant=tenant, parent=None, is_active=True
        ).order_by('order')
        
        serializer = OrganizationalUnitTreeSerializer(roots, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def move(self, request, pk=None):
        unit = self.get_object()
        new_parent_id = request.data.get('parent_id')
        new_order = request.data.get('order')
        
        if new_parent_id:
            unit.parent_id = new_parent_id
        if new_order is not None:
            unit.order = new_order
        unit.save()
        
        return Response(OrganizationalUnitSerializer(unit).data)


class PositionViewSet(viewsets.ModelViewSet):
    """Position management API."""
    serializer_class = PositionSerializer
    permission_classes = [IsTenantAdmin]

    def get_queryset(self):
        tenant = self.request.tenant
        return Position.objects.filter(unit__tenant=tenant) if tenant else Position.objects.none()

    def perform_create(self, serializer):
        serializer.save()
