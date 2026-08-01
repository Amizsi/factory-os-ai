from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel, BaseModel


class SecurityPolicy(TenantAwareModel):
    """Security policies for a tenant."""
    
    # Password policy
    password_min_length = models.PositiveIntegerField(default=8)
    password_require_uppercase = models.BooleanField(default=True)
    password_require_digit = models.BooleanField(default=True)
    password_require_special = models.BooleanField(default=True)
    password_history_count = models.PositiveIntegerField(default=5)
    password_max_age_days = models.PositiveIntegerField(default=90)
    
    # Session policy
    max_concurrent_sessions = models.PositiveIntegerField(default=3)
    session_timeout_minutes = models.PositiveIntegerField(default=30)
    idle_timeout_minutes = models.PositiveIntegerField(default=15)
    remember_device_days = models.PositiveIntegerField(default=30)
    
    # MFA policy
    mfa_enforced = models.BooleanField(default=False)
    mfa_allowed_methods = models.JSONField(default=list, blank=True)
    mfa_remember_device = models.BooleanField(default=True)
    
    # Login policy
    max_login_attempts = models.PositiveIntegerField(default=5)
    lockout_duration_minutes = models.PositiveIntegerField(default=30)
    captcha_after_attempts = models.PositiveIntegerField(default=3)
    notify_on_new_device = models.BooleanField(default=True)
    
    # IP policy
    whitelist_enabled = models.BooleanField(default=False)
    geo_restriction_enabled = models.BooleanField(default=False)
    allowed_countries = models.JSONField(default=list, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("خط مشی امنیتی")
        verbose_name_plural = _("خط مشی‌های امنیتی")

    def __str__(self):
        return f"Security Policy: {self.tenant.name}"


class IPWhitelist(TenantAwareModel):
    """IP whitelist entries."""
    
    ip_address = models.GenericIPAddressField(verbose_name=_("آدرس IP"))
    description = models.CharField(max_length=255, blank=True, default='')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("IP مجاز")
        verbose_name_plural = _("IPهای مجاز")
        unique_together = ['tenant', 'ip_address']


class IPBlacklist(TenantAwareModel):
    """IP blacklist entries."""
    
    ip_address = models.GenericIPAddressField()
    reason = models.CharField(max_length=255, blank=True, default='')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("IP ممنوع")
        verbose_name_plural = _("IPهای ممنوع")
