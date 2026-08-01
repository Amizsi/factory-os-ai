from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel, BaseModel

class BackupJob(TenantAwareModel):
    STATUSES = [('running', 'در حال اجرا'), ('completed', 'تکمیل'), ('failed', 'خطا'), ('pending', 'در انتظار')]
    TYPES = [('full', 'کامل'), ('incremental', 'افزایشی'), ('config', 'تنظیمات'), ('manual', 'دستی')]
    backup_type = models.CharField(max_length=20, choices=TYPES)
    status = models.CharField(max_length=20, choices=STATUSES, default='pending')
    file_size_bytes = models.BigIntegerField(null=True)
    file_path = models.CharField(max_length=500, blank=True, default='')
    encryption_enabled = models.BooleanField(default=True)
    retention_days = models.PositiveIntegerField(default=30)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True, default='')
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    class Meta:
        ordering = ['-created_at']

class BackupConfig(TenantAwareModel):
    auto_backup_enabled = models.BooleanField(default=True)
    backup_time = models.TimeField(default='03:00')
    retention_days = models.PositiveIntegerField(default=30)
    encryption_enabled = models.BooleanField(default=True)
    destination = models.CharField(max_length=50, default='local', choices=[('local', 'محلی'), ('s3', 'S3/Cloud')])
    s3_bucket = models.CharField(max_length=255, blank=True, default='')
    notify_on_failure = models.BooleanField(default=True)
    notify_email = models.EmailField(blank=True, default='')
    updated_at = models.DateTimeField(auto_now=True)
