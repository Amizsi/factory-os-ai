from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel


class AuditLog(BaseModel):
    """Audit trail for all state-changing operations."""
    
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.SET_NULL, null=True, blank=True)
    user = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=255, verbose_name=_("عملیات"))
    resource = models.CharField(max_length=255, verbose_name=_("منبع"), db_index=True)
    method = models.CharField(max_length=10, blank=True, default='')
    status_code = models.PositiveIntegerField(null=True, blank=True)
    request_data = models.JSONField(default=dict, blank=True)
    response_data = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True, default='')
    duration_ms = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        verbose_name = _("لاگ حسابرسی")
        verbose_name_plural = _("لاگ‌های حسابرسی")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['tenant', 'created_at']),
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['action']),
            models.Index(fields=['resource']),
        ]


class ActivityLog(BaseModel):
    """User activity stream."""
    
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.SET_NULL, null=True, blank=True)
    user = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True)
    activity_type = models.CharField(max_length=100, db_index=True)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default='')
    metadata = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        verbose_name = _("فعالیت")
        verbose_name_plural = _("فعالیت‌ها")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['tenant', 'created_at']),
            models.Index(fields=['activity_type']),
        ]


class SecurityLog(BaseModel):
    """Security-related events."""
    
    LOG_LEVELS = [
        ('info', _('اطلاعات')), ('warning', _('هشدار')),
        ('error', _('خطا')), ('critical', _('بحرانی')),
    ]
    
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.SET_NULL, null=True, blank=True)
    level = models.CharField(max_length=20, choices=LOG_LEVELS, default='info')
    event_type = models.CharField(max_length=100, db_index=True)
    message = models.TextField()
    user = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = _("رویداد امنیتی")
        verbose_name_plural = _("رویدادهای امنیتی")
        ordering = ['-created_at']
