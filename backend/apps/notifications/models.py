from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel, BaseModel

class Notification(TenantAwareModel):
    PRIORITIES = [('high', 'مهم'), ('medium', 'متوسط'), ('low', 'عادی')]
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=255)
    message = models.TextField()
    notification_type = models.CharField(max_length=100, db_index=True)
    priority = models.CharField(max_length=10, choices=PRIORITIES, default='medium')
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    action_url = models.CharField(max_length=500, blank=True, default='')
    metadata = models.JSONField(default=dict, blank=True)
    class Meta:
        ordering = ['-created_at']
        indexes = [models.Index(fields=['user', 'is_read'])]

class NotificationTemplate(TenantAwareModel):
    name = models.CharField(max_length=255)
    code = models.SlugField(max_length=100, unique=True)
    subject = models.CharField(max_length=255)
    body = models.TextField(help_text="Use {{variables}} syntax")
    channels = models.JSONField(default=list)
    is_active = models.BooleanField(default=True)
    
class NotificationRule(TenantAwareModel):
    name = models.CharField(max_length=255)
    event_type = models.CharField(max_length=100)
    channels = models.JSONField(default=list)
    conditions = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)
