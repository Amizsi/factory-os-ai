from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel

class HealthCheck(BaseModel):
    service = models.CharField(max_length=100)
    status = models.CharField(max_length=20)
    latency_ms = models.PositiveIntegerField(null=True)
    message = models.TextField(blank=True, default='')
    checked_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ['-checked_at']

class ServerMetric(BaseModel):
    server_name = models.CharField(max_length=255)
    cpu_percent = models.FloatField(null=True)
    memory_percent = models.FloatField(null=True)
    disk_percent = models.FloatField(null=True)
    network_in_mbps = models.FloatField(null=True)
    network_out_mbps = models.FloatField(null=True)
    collected_at = models.DateTimeField(auto_now_add=True, db_index=True)
    class Meta:
        ordering = ['-collected_at']
        indexes = [models.Index(fields=['server_name', 'collected_at'])]
