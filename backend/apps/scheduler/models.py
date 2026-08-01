from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel

class ScheduledTask(TenantAwareModel):
    STATUSES = [('active', 'فعال'), ('paused', 'متوقف'), ('completed', 'تکمیل'), ('failed', 'خطا')]
    name = models.CharField(max_length=255)
    task_type = models.CharField(max_length=100)
    cron_expression = models.CharField(max_length=100, help_text="کوارتز کرون")
    timezone = models.CharField(max_length=64, default='Asia/Tehran')
    payload = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=20, choices=STATUSES, default='active')
    max_retries = models.PositiveIntegerField(default=3)
    retry_delay_seconds = models.PositiveIntegerField(default=300)
    timeout_seconds = models.PositiveIntegerField(default=3600)
    notify_on_failure = models.BooleanField(default=True)
    notify_on_success = models.BooleanField(default=False)
    last_run_at = models.DateTimeField(null=True, blank=True)
    last_run_status = models.CharField(max_length=20, blank=True, default='')
    next_run_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    class Meta:
        ordering = ['-created_at']

class TaskExecution(models.Model):
    task = models.ForeignKey(ScheduledTask, on_delete=models.CASCADE, related_name='executions')
    status = models.CharField(max_length=20)
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    duration_ms = models.PositiveIntegerField(null=True)
    result = models.JSONField(default=dict, blank=True)
    error_message = models.TextField(blank=True, default='')
    attempt = models.PositiveIntegerField(default=1)
    class Meta:
        ordering = ['-started_at']
