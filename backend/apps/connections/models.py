from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel
from apps.core.utils.encryption import encrypt_value, decrypt_value


class Connection(TenantAwareModel):
    """External service connection configuration."""
    
    CONNECTION_TYPES = [
        ('rest_api', 'REST API'), ('webhook', 'Webhook'),
        ('mqtt', 'MQTT'), ('smtp', 'SMTP'),
        ('s3', 'S3/MinIO'), ('ftp', 'FTP/SFTP'),
        ('ldap', 'LDAP'), ('database', 'Database'),
        ('sms', 'SMS Gateway'), ('custom', 'سفارشی'),
    ]
    
    name = models.CharField(max_length=255)
    connection_type = models.CharField(max_length=20, choices=CONNECTION_TYPES)
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات (رمز شده)"))
    status = models.CharField(max_length=20, default='disconnected')
    is_active = models.BooleanField(default=True)
    last_test_at = models.DateTimeField(null=True, blank=True)
    last_test_success = models.BooleanField(null=True)
    error_message = models.TextField(blank=True, default='')
    version = models.PositiveIntegerField(default=1)
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = _("اتصال")
        verbose_name_plural = _("اتصالات")
        ordering = ['name']


class Webhook(TenantAwareModel):
    """Webhook endpoint configuration."""
    
    name = models.CharField(max_length=255)
    url = models.URLField(max_length=500)
    secret = models.CharField(max_length=255, blank=True, default='')
    events = models.JSONField(default=list, verbose_name=_("رویدادها"))
    is_active = models.BooleanField(default=True)
    retry_count = models.PositiveIntegerField(default=3)
    timeout_seconds = models.PositiveIntegerField(default=30)
    last_delivery_at = models.DateTimeField(null=True, blank=True)
    last_delivery_status = models.CharField(max_length=20, blank=True, default='')
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = _("وب‌هوک")
        verbose_name_plural = _("وب‌هوک‌ها")


class WebhookLog(models.Model):
    """Webhook delivery log."""
    
    webhook = models.ForeignKey(Webhook, on_delete=models.CASCADE, related_name='logs')
    event = models.CharField(max_length=100)
    payload = models.JSONField(default=dict)
    response_status = models.PositiveIntegerField(null=True)
    response_body = models.TextField(blank=True, default='')
    success = models.BooleanField(default=False)
    attempt = models.PositiveIntegerField(default=1)
    duration_ms = models.PositiveIntegerField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
