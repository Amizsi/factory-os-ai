from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from .models import APIKey


class APIKeyAuthentication(BaseAuthentication):
    """API key-based authentication for machine-to-machine access."""

    def authenticate(self, request):
        api_key = request.META.get('HTTP_X_API_KEY')
        if not api_key:
            return None  # No API key, let other backends try

        prefix = api_key[:20]
        from django.utils.crypto import pbkdf2
        import hashlib
        
        key_hash = hashlib.sha256(api_key.encode()).hexdigest()
        
        try:
            key = APIKey.objects.get(
                key_prefix=prefix,
                is_active=True,
            )
        except APIKey.DoesNotExist:
            raise AuthenticationFailed('Invalid API key')

        # Verify hash
        if key.key_hash != key_hash:
            raise AuthenticationFailed('Invalid API key')
        
        # Check expiry
        from django.utils import timezone
        if key.expires_at and timezone.now() > key.expires_at:
            raise AuthenticationFailed('API key expired')
        
        # Update last used
        key.last_used_at = timezone.now()
        key.save(update_fields=['last_used_at'])
        
        return (key.created_by, key)
