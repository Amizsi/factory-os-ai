from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel


class ErrorGroup(BaseModel):
    """Grouped errors (same fingerprint)."""
    
    fingerprint = models.CharField(max_length=255, unique=True, db_index=True)
    error_type = models.CharField(max_length=255)
    message = models.TextField()
    module = models.CharField(max_length=255, blank=True, default='')
    first_seen = models.DateTimeField(auto_now_add=True)
    last_seen = models.DateTimeField(auto_now=True)
    occurrence_count = models.PositiveIntegerField(default=0)
    
    STATUS_CHOICES = [
        ('unresolved', _('بررسی نشده')),
        ('in_progress', _('در حال بررسی')),
        ('resolved', _('رفع شده')),
        ('ignored', _('نادیده گرفته شده')),
    ]
    SEVERITY_CHOICES = [
        ('critical', 'P1 - بحرانی'),
        ('high', 'P2 - بالا'),
        ('medium', 'P3 - متوسط'),
        ('low', 'P4 - کم'),
    ]
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='unresolved')
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default='medium')
    assignee = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_errors')
    release = models.CharField(max_length=100, blank=True, default='')
    commit = models.CharField(max_length=100, blank=True, default='')
    environment = models.CharField(max_length=50, blank=True, default='production')
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        verbose_name = _("گروه خطا")
        verbose_name_plural = _("گروه‌های خطا")
        ordering = ['-last_seen']


class ErrorLog(BaseModel):
    """Individual error occurrence."""
    
    group = models.ForeignKey(ErrorGroup, on_delete=models.CASCADE, related_name='occurrences')
    stack_trace = models.TextField(blank=True, default='')
    request_url = models.CharField(max_length=500, blank=True, default='')
    request_method = models.CharField(max_length=10, blank=True, default='')
    request_data = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True)
    user_agent = models.TextField(blank=True, default='')
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        verbose_name = _("رخداد خطا")
        verbose_name_plural = _("رخدادهای خطا")
        ordering = ['-created_at']


class ErrorComment(BaseModel):
    """Comments on error groups."""
    
    group = models.ForeignKey(ErrorGroup, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE)
    text = models.TextField()
    
    class Meta:
        ordering = ['created_at']
