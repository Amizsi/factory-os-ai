"""
Tenant Resolver Middleware

Resolves the current tenant from:
1. Subdomain (tenant.factoryos.com)
2. X-Tenant-ID header (for API calls)
3. Path prefix (/api/tenants/{slug}/...)
4. JWT claim (tenant_id)

Sets request.tenant globally for use in views and models.
"""

import re
from threading import local
from django.core.exceptions import ValidationError
from django.utils.deprecation import MiddlewareMixin
from django.http import Http404

_thread_locals = local()


def get_current_tenant():
    """Get the current tenant from thread-local storage."""
    return getattr(_thread_locals, 'tenant', None)


def get_current_user():
    """Get the current user from thread-local storage."""
    return getattr(_thread_locals, 'user', None)


class TenantResolverMiddleware(MiddlewareMixin):
    """Resolve tenant for every request."""

    def process_request(self, request):
        tenant = None
        tenant_id = None

        # 1. Extract from JWT token (if authenticated)
        if request.user and request.user.is_authenticated:
            from apps.accounts.models import TenantUser
            tu = TenantUser.objects.filter(
                user=request.user
            ).select_related('tenant').first()
            if tu:
                tenant = tu.tenant

        # 2. Extract from X-Tenant-ID header
        if not tenant:
            header_id = request.META.get('HTTP_X_TENANT_ID')
            if header_id:
                from apps.tenants.models import Tenant
                try:
                    tenant = Tenant.objects.get(id=header_id)
                except Tenant.DoesNotExist:
                    pass

        # 3. Extract from subdomain
        if not tenant:
            host = request.get_host().split(':')[0]
            match = re.match(r'^([^.]+)\.', host)
            if match:
                slug = match.group(1)
                from apps.tenants.models import Tenant
                try:
                    tenant = Tenant.objects.get(slug=slug)
                except Tenant.DoesNotExist:
                    pass

        # 4. Extract from URL path (/api/tenants/{slug}/...)
        if not tenant:
            path_match = re.match(r'^/api/tenants/([^/]+)/', request.path)
            if path_match:
                slug_or_id = path_match.group(1)
                from apps.tenants.models import Tenant
                try:
                    tenant = Tenant.objects.get(id=slug_or_id)
                except (Tenant.DoesNotExist, ValueError, ValidationError):
                    try:
                        tenant = Tenant.objects.get(slug=slug_or_id)
                    except Tenant.DoesNotExist:
                        pass

        # 5. Extract from session (last used tenant)
        if not tenant and 'tenant_id' in request.session:
            from apps.tenants.models import Tenant
            try:
                tenant = Tenant.objects.get(id=request.session['tenant_id'])
            except Tenant.DoesNotExist:
                pass

        # Set tenant on request and thread-local
        request.tenant = tenant
        _thread_locals.tenant = tenant
        _thread_locals.user = request.user if request.user.is_authenticated else None

    def process_response(self, request, response):
        if hasattr(request, 'tenant') and request.tenant:
            response['X-Tenant-ID'] = str(request.tenant.id)
        return response
