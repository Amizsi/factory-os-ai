"""
Permission evaluation engine.
"""

from django.core.cache import cache
from apps.core.utils.cache import get_cached_permissions, set_cached_permissions


class PermissionEngine:
    """Evaluates user permissions considering roles, hierarchy, and overrides."""

    @staticmethod
    def has_permission(user, permission_code, tenant=None):
        if user.is_superuser:
            return True

        if tenant is None:
            from apps.core.middlewares.tenant import get_current_tenant
            tenant = get_current_tenant()

        if not tenant:
            return False

        permissions = PermissionEngine._get_effective_permissions(user, tenant)
        return permission_code in permissions.get('allow', set()) and                permission_code not in permissions.get('deny', set())

    @staticmethod
    def has_object_permission(user, permission_codes, obj):
        return PermissionEngine.has_permission(user, permission_codes[0] if permission_codes else '')

    @staticmethod
    def get_user_permissions(user, tenant):
        perms = PermissionEngine._get_effective_permissions(user, tenant)
        return perms.get('allow', set())

    @staticmethod
    def _get_effective_permissions(user, tenant):
        cache_key = f'effective_perms:{user.id}:{tenant.id}'
        cached = cache.get(cache_key)
        if cached:
            return cached

        from .models import RolePermission, UserPermissionOverride
        
        allow = set()
        deny = set()

        # Get permissions from all active roles
        role_perms = RolePermission.objects.filter(
            role__tenant_users__user=user,
            role__tenant_users__tenant=tenant,
            role__tenant_users__is_active=True,
        ).select_related('permission')

        for rp in role_perms:
            if rp.is_denied:
                deny.add(rp.permission.code)
            elif rp.is_granted:
                allow.add(rp.permission.code)

        # Direct user overrides
        overrides = UserPermissionOverride.objects.filter(
            user=user, tenant=tenant
        ).select_related('permission')

        for ov in overrides:
            if ov.is_denied:
                allow.discard(ov.permission.code)
                deny.add(ov.permission.code)
            elif ov.is_granted:
                deny.discard(ov.permission.code)
                allow.add(ov.permission.code)

        result = {'allow': allow, 'deny': deny}
        cache.set(cache_key, result, 300)
        return result

    @staticmethod
    def invalidate_cache(user_id, tenant_id):
        cache.delete(f'effective_perms:{user_id}:{tenant_id}')
