"""
Cache utilities for permission and configuration caching.
"""

from django.core.cache import cache


def get_cached_permissions(user_id, tenant_id):
    """Get cached permissions for a user in a tenant context."""
    key = f'perms:{user_id}:{tenant_id}'
    return cache.get(key)


def set_cached_permissions(user_id, tenant_id, permissions, timeout=300):
    """Cache permissions for 5 minutes."""
    key = f'perms:{user_id}:{tenant_id}'
    cache.set(key, permissions, timeout)


def invalidate_permission_cache(user_id=None, tenant_id=None):
    """Invalidate permission cache."""
    if user_id and tenant_id:
        cache.delete(f'perms:{user_id}:{tenant_id}')
    elif user_id:
        cache.delete_pattern(f'perms:{user_id}:*')
    elif tenant_id:
        cache.delete_pattern(f'perms:*:{tenant_id}')


def get_cached_value(key, timeout=300):
    """Get a cached value."""
    return cache.get(key)


def set_cached_value(key, value, timeout=300):
    """Set a cached value with default 5 min timeout."""
    cache.set(key, value, timeout)
