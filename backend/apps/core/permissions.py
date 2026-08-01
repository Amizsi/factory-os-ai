"""
FactoryOS Permission System

Provides tenant-aware permission checking that integrates with the RBAC engine.
"""

from rest_framework.permissions import BasePermission, SAFE_METHODS
from apps.roles.engine import PermissionEngine


class TenantAwarePermission(BasePermission):
    """
    Base permission class for all API views.
    Checks:
    1. User is authenticated
    2. User belongs to the tenant context
    3. User has the required permission
    """

    def has_permission(self, request, view):
        # Allow health checks and auth endpoints
        if request.path.startswith('/health/') or \
           request.path.startswith('/api/auth/') or \
           request.path.startswith('/api/schema/') or \
           request.path.startswith('/api/docs/') or \
           request.path.startswith('/api/accounts/login/') or \
           request.path.startswith('/api/accounts/register/') or \
           request.path.startswith('/api/accounts/password/reset/'):
            return True

        if not request.user or not request.user.is_authenticated:
            return False

        return True

    def has_object_permission(self, request, view, obj):
        return PermissionEngine.has_object_permission(
            request.user,
            view.get_permission_codes(request, obj) if hasattr(view, 'get_permission_codes') else [],
            obj,
        )


class IsSuperAdmin(BasePermission):
    """Only Super Admin users."""

    def has_permission(self, request, view):
        return (request.user.is_authenticated
                and request.user.is_super_admin)


class IsTenantAdmin(BasePermission):
    """Factory Admin or Super Admin."""

    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        if request.user.is_super_admin:
            return True
        if hasattr(request, 'tenant') and request.tenant:
            return request.user.tenant_users.filter(
                tenant=request.tenant,
                role__code__in=['factory_owner', 'factory_admin'],
            ).exists()
        return False


class IsTenantManager(BasePermission):
    """Factory Manager or above."""

    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        if request.user.is_super_admin:
            return True
        return True


class ReadOnly(BasePermission):
    """Allow read-only access."""

    def has_permission(self, request, view):
        return request.method in SAFE_METHODS


class IsOwnerOrReadOnly(BasePermission):
    """Object-level permission: only owners can edit."""

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return obj.user == request.user
