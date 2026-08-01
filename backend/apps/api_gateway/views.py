from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import APIKey, OAuthClient, APIUsageLog
from apps.core.permissions import IsSuperAdmin, IsTenantAdmin
import secrets, hashlib


class APIKeyViewSet(viewsets.ModelViewSet):
    """API key management."""
    filter_backends = [filters.SearchFilter]
    search_fields = ['name']
    permission_classes = [IsTenantAdmin]

    def get_queryset(self):
        tenant = self.request.tenant
        return APIKey.objects.filter(tenant=tenant) if tenant else APIKey.objects.none()

    def perform_create(self, serializer):
        # Generate key
        raw_key = f"fos_{secrets.token_hex(32)}"
        prefix = raw_key[:20]
        key_hash = hashlib.sha256(raw_key.encode()).hexdigest()
        
        serializer.save(
            tenant=self.request.tenant,
            created_by=self.request.user,
            key_prefix=prefix,
            key_hash=key_hash,
        )
        
        # Return raw key only once
        return Response({
            **serializer.data,
            'raw_key': raw_key,
            'warning': 'این کلید فقط یکبار نمایش داده می‌شود',
        }, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def revoke(self, request, pk=None):
        key = self.get_object()
        key.is_active = False
        key.save()
        return Response({'status': 'revoked'})

    @action(detail=False, methods=['get'])
    def usage(self, request):
        tenant = self.request.tenant
        logs = APIUsageLog.objects.filter(tenant=tenant)[:100]
        from .serializers import APIUsageLogSerializer
        return Response(APIUsageLogSerializer(logs, many=True).data)


class OAuthClientViewSet(viewsets.ModelViewSet):
    """OAuth2 client management."""
    permission_classes = [IsSuperAdmin]

    def get_queryset(self):
        tenant = self.request.tenant
        return OAuthClient.objects.filter(tenant=tenant) if tenant else OAuthClient.objects.none()

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)
