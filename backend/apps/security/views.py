from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import SecurityPolicy, IPWhitelist, IPBlacklist
from .serializers import SecurityPolicySerializer, IPWhitelistSerializer, IPBlacklistSerializer
from apps.core.permissions import IsSuperAdmin, IsTenantAdmin


class SecurityPolicyViewSet(viewsets.ModelViewSet):
    """Security policy API."""
    serializer_class = SecurityPolicySerializer
    permission_classes = [IsSuperAdmin]

    def get_queryset(self):
        tenant = self.request.tenant
        if tenant:
            return SecurityPolicy.objects.filter(tenant=tenant)
        return SecurityPolicy.objects.none()

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class IPWhitelistViewSet(viewsets.ModelViewSet):
    """IP whitelist API."""
    serializer_class = IPWhitelistSerializer
    permission_classes = [IsTenantAdmin]

    def get_queryset(self):
        tenant = self.request.tenant
        return IPWhitelist.objects.filter(tenant=tenant) if tenant else IPWhitelist.objects.none()

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class IPBlacklistViewSet(viewsets.ModelViewSet):
    """IP blacklist API."""
    serializer_class = IPBlacklistSerializer
    permission_classes = [IsTenantAdmin]

    def get_queryset(self):
        tenant = self.request.tenant
        return IPBlacklist.objects.filter(tenant=tenant) if tenant else IPBlacklist.objects.none()

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)
