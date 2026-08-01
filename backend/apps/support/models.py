from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel, BaseModel

class SupportTicket(TenantAwareModel):
    PRIORITIES = [('low', 'پایین'), ('medium', 'متوسط'), ('high', 'بالا'), ('critical', 'بحرانی')]
    STATUSES = [('open', 'باز'), ('in_progress', 'در حال بررسی'), ('waiting', 'منتظر پاسخ'), ('resolved', 'حل شده'), ('closed', 'بسته شده')]
    title = models.CharField(max_length=255)
    description = models.TextField()
    priority = models.CharField(max_length=10, choices=PRIORITIES, default='medium')
    status = models.CharField(max_length=20, choices=STATUSES, default='open')
    created_by = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='tickets')
    assigned_to = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_tickets')
    category = models.CharField(max_length=100, blank=True, default='')
    class Meta:
        ordering = ['-created_at']

class TicketMessage(TenantAwareModel):
    ticket = models.ForeignKey(SupportTicket, on_delete=models.CASCADE, related_name='messages')
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE)
    message = models.TextField()
    attachments = models.JSONField(default=list, blank=True)
    class Meta:
        ordering = ['created_at']

class KnowledgeBaseArticle(TenantAwareModel):
    title = models.CharField(max_length=255)
    content = models.TextField()
    category = models.CharField(max_length=100, blank=True, default='')
    tags = models.JSONField(default=list, blank=True)
    is_published = models.BooleanField(default=False)
    views_count = models.PositiveIntegerField(default=0)
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    class Meta:
        ordering = ['-created_at']

class Announcement(TenantAwareModel):
    title = models.CharField(max_length=255)
    content = models.TextField()
    priority = models.CharField(max_length=10, default='medium')
    is_active = models.BooleanField(default=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    class Meta:
        ordering = ['-created_at']
