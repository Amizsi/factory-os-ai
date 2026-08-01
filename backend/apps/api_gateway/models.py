from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel, BaseModel
from apps.core.utils.encryption import encrypt_value, decrypt_value


class APIKey(TenantAwareModel):
    """API key for programmatic access."""
    
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    key_prefix = models.CharField(max_length=20, verbose_name=_("پیشوند"))
    key_hash = models.CharField(max_length=255, verbose_name=_("هش کلید"))
    scopes = models.JSONField(default=list, blank=True, verbose_name=_("دسترسی‌ها"))
    ip_restrictions = models.JSONField(default=list, blank=True)
    rate_limit_per_minute = models.PositiveIntegerField(default=60)
    daily_limit = models.PositiveIntegerField(default=10000)
    monthly_limit = models.PositiveIntegerField(default=100000)
    expires_at = models.DateTimeField(null=True, blank=True)
    last_used_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = _("کلید API")
        verbose_name_plural = _("کلیدهای API")


class OAuthClient(TenantAwareModel):
    """OAuth2 client registration."""
    
    client_id = models.CharField(max_length=255, unique=True)
    client_secret = models.CharField(max_length=255)
    redirect_uris = models.JSONField(default=list)
    grant_types = models.JSONField(default=list)
    scopes = models.JSONField(default=list)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = _("کلاینت OAuth")
        verbose_name_plural = _("کلاینت‌های OAuth")


class APIUsageLog(BaseModel):
    """API usage tracking."""
    
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.SET_NULL, null=True)
    api_key = models.ForeignKey(APIKey, on_delete=models.SET_NULL, null=True)
    user = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    method = models.CharField(max_length=10)
    path = models.CharField(max_length=500)
    status_code = models.PositiveIntegerField()
    ip_address = models.GenericIPAddressField(null=True)
    duration_ms = models.PositiveIntegerField(null=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        verbose_name = _("لاگ مصرف API")
        verbose_name_plural = _("لاگ‌های مصرف API")
        ordering = ['-created_at']
