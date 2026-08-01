from rest_framework.throttling import SimpleRateThrottle


class TenantRateThrottle(SimpleRateThrottle):
    """Rate limiting based on tenant."""
    scope = 'tenant'

    def get_cache_key(self, request, view):
        tenant_id = getattr(request, 'tenant_id', None) or                     getattr(request, 'tenant', None)
        if tenant_id:
            return f'throttle_tenant_{tenant_id}'
        return None


class APIKeyRateThrottle(SimpleRateThrottle):
    """Rate limiting based on API key."""
    scope = 'apikey'

    def get_cache_key(self, request, view):
        api_key = request.META.get('HTTP_X_API_KEY')
        if api_key:
            return f'throttle_apikey_{api_key[:20]}'
        return None


class LoginRateThrottle(SimpleRateThrottle):
    scope = 'login'

    def get_cache_key(self, request, view):
        email = request.data.get('email', '')
        return f'throttle_login_{email}'


class MFARateThrottle(SimpleRateThrottle):
    scope = 'mfa'

    def get_cache_key(self, request, view):
        user_id = getattr(request.user, 'id', 'anon')
        return f'throttle_mfa_{user_id}'
