
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class MonitorStatus(models.TextChoices):
    HEALTHY = "healthy", _("سالم")
    WARNING = "warning", _("اخطار")
    CRITICAL = "critical", _("بحرانی")
    DOWN = "down", _("قطع")
    UNKNOWN = "unknown", _("نامشخص")


class LiveMonitor(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    monitor_type = models.CharField(max_length=50, verbose_name=_("نوع مانیتور"))  # plc, system, network, database
    target_id = models.UUIDField(null=True, blank=True, verbose_name=_("شناسه هدف"))
    status = models.CharField(max_length=20, choices=MonitorStatus.choices, default=MonitorStatus.UNKNOWN, verbose_name=_("وضعیت"))
    metrics = models.JSONField(default=dict, blank=True, verbose_name=_("معیارها"))
    last_value = models.TextField(blank=True, null=True, verbose_name=_("آخرین مقدار"))
    last_checked_at = models.DateTimeField(null=True, blank=True, verbose_name=_("آخرین بررسی"))
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("مانیتور زنده")
        verbose_name_plural = _("مانیتورهای زنده")
        indexes = [models.Index(fields=["monitor_type", "status"])]


class Heartbeat(TenantAwareModel):
    source_type = models.CharField(max_length=50, verbose_name=_("نوع منبع"))  # plc, service, device
    source_id = models.UUIDField(verbose_name=_("شناسه منبع"))
    status = models.CharField(max_length=20, default="alive", verbose_name=_("وضعیت"))
    latency_ms = models.IntegerField(default=0, verbose_name=_("تأخیر (ms)"))
    packet_loss = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name=_("درصد بسته‌های از دست رفته"))
    bandwidth = models.BigIntegerField(default=0, verbose_name=_("پهنای باند (bps)"))
    cpu_usage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name=_("مصرف CPU"))
    memory_usage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name=_("مصرف حافظه"))
    disk_usage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name=_("مصرف دیسک"))
    error_message = models.TextField(blank=True, default="", verbose_name=_("پیام خطا"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ"))

    class Meta:
        verbose_name = _("Heartbeat")
        verbose_name_plural = _("Heartbeat‌ها")
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["source_type", "source_id", "-created_at"])]


class PerformanceMetric(TenantAwareModel):
    metric_type = models.CharField(max_length=50, verbose_name=_("نوع معیار"))
    metric_name = models.CharField(max_length=255, verbose_name=_("نام معیار"))
    value = models.DecimalField(max_digits=20, decimal_places=5, verbose_name=_("مقدار"))
    unit = models.CharField(max_length=50, blank=True, default="", verbose_name=_("واحد"))
    tags = models.JSONField(default=dict, blank=True, verbose_name=_("برچسب‌ها"))
    recorded_at = models.DateTimeField(auto_now_add=True, verbose_name=_("زمان ثبت"))

    class Meta:
        verbose_name = _("معیار عملکرد")
        verbose_name_plural = _("معیارهای عملکرد")
        ordering = ["-recorded_at"]
        indexes = [models.Index(fields=["metric_type", "metric_name", "-recorded_at"])]
