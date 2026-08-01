import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.core.models import TenantAwareModel


class IncidentPriority(models.TextChoices):
    CRITICAL = "critical", _("بحرانی")
    HIGH = "high", _("بالا")
    MEDIUM = "medium", _("متوسط")
    LOW = "low", _("کم")


class IncidentCategory(models.TextChoices):
    PROBLEM = "problem", _("مشکل")
    REQUEST = "request", _("درخواست")
    CHANGE = "change", _("تغییر")
    SECURITY = "security", _("امنیتی")
    MAINTENANCE = "maintenance", _("نگهداری")
    QUALITY = "quality", _("کیفیت")
    SAFETY = "safety", _("ایمنی")
    ENVIRONMENTAL = "environmental", _("زیست محیطی")
    OTHER = "other", _("سایر")


class IncidentStatus(models.TextChoices):
    NEW = "new", _("جدید")
    ASSIGNED = "assigned", _("اختصاص داده شده")
    IN_PROGRESS = "in_progress", _("در حال انجام")
    WAITING = "waiting", _("منتظر")
    RESOLVED = "resolved", _("رفع شده")
    CLOSED = "closed", _("بسته شده")
    CANCELLED = "cancelled", _("لغو شده")


class IncidentSource(models.TextChoices):
    ALARM = "alarm", _("هشدار")
    MANUAL = "manual", _("دستی")
    FORM = "form", _("فرم")
    API = "api", "API"
    EMAIL = "email", "Email"
    SYSTEM = "system", _("سیستم")
    SCHEDULED = "scheduled", _("برنامه‌ریزی شده")


class Incident(TenantAwareModel):
    """Main incident record."""
    title = models.CharField(max_length=500, verbose_name=_("عنوان"))
    description = models.TextField(verbose_name=_("توضیحات"))
    category = models.CharField(max_length=30, choices=IncidentCategory.choices, default=IncidentCategory.PROBLEM, verbose_name=_("دسته"))
    priority = models.CharField(max_length=20, choices=IncidentPriority.choices, default=IncidentPriority.MEDIUM, verbose_name=_("اولویت"))
    status = models.CharField(max_length=20, choices=IncidentStatus.choices, default=IncidentStatus.NEW, verbose_name=_("وضعیت"))
    source = models.CharField(max_length=20, choices=IncidentSource.choices, default=IncidentSource.MANUAL, verbose_name=_("منبع"))

    # Related objects
    alarm_event = models.ForeignKey("alarms.AlarmEvent", on_delete=models.SET_NULL, null=True, blank=True, related_name="incidents", verbose_name=_("رویداد هشدار"))
    alarm_rule = models.ForeignKey("alarms.AlarmRule", on_delete=models.SET_NULL, null=True, blank=True, related_name="incidents", verbose_name=_("قانون هشدار"))
    factory_area = models.CharField(max_length=255, blank=True, default="", verbose_name=_("محل"))
    machine = models.CharField(max_length=255, blank=True, default="", verbose_name=_("ماشین"))
    equipment = models.CharField(max_length=255, blank=True, default="", verbose_name=_("تجهیزات"))

    # Assignment
    assigned_to = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="incidents_assigned", verbose_name=_("اختصاص داده شده به"))
    assigned_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ اختصاص"))
    assigned_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="incidents_assigned_by", verbose_name=_("اختصاص داده شده توسط"))

    # SLA
    sla_deadline = models.DateTimeField(null=True, blank=True, verbose_name=_("مهلت SLA"))
    sla_breached = models.BooleanField(default=False, verbose_name=_("SLA نقض شد"))
    sla_breached_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ نقض SLA"))
    response_time_minutes = models.IntegerField(null=True, blank=True, verbose_name=_("زمان پاسخ (دقیقه)"))
    resolution_time_minutes = models.IntegerField(null=True, blank=True, verbose_name=_("زمان رفع (دقیقه)"))

    # Resolution
    resolved_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="incidents_resolved", verbose_name=_("رفع شده توسط"))
    resolved_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ رفع"))
    resolution = models.TextField(blank=True, default="", verbose_name=_("راه حل"))
    root_cause = models.TextField(blank=True, default="", verbose_name=_("علت ریشه‌ای"))

    # Cost
    estimated_cost = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True, verbose_name=_("هزینه تخمینی"))
    actual_cost = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True, verbose_name=_("هزینه واقعی"))
    downtime_minutes = models.IntegerField(null=True, blank=True, verbose_name=_("زمان توقف (دقیقه)"))

    # Impact
    impact_level = models.IntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(10)], verbose_name=_("سطح تأثیر"))
    affected_production = models.BooleanField(default=False, verbose_name=_("تولید تحت تأثیر"))
    affected_quality = models.BooleanField(default=False, verbose_name=_("کیفیت تحت تأثیر"))
    affected_safety = models.BooleanField(default=False, verbose_name=_("ایمنی تحت تأثیر"))

    # Metadata
    tags = models.JSONField(default=list, blank=True, verbose_name=_("برچسب‌ها"))
    closed_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="incidents_closed", verbose_name=_("بسته شده توسط"))
    closed_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ بسته شدن"))
    closed_note = models.TextField(blank=True, default="", verbose_name=_("یادداشت بسته شدن"))
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="incidents_created", verbose_name=_("ایجاد کننده"))
    incident_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ حادثه"))

    class Meta:
        verbose_name = _("حادثه")
        verbose_name_plural = _("حوادث")
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["tenant", "priority"]),
            models.Index(fields=["assigned_to", "status"]),
            models.Index(fields=["category", "status"]),
        ]

    def __str__(self):
        return f"[{self.get_priority_display()}] {self.title[:60]}"


class IncidentTimeline(TenantAwareModel):
    """Timeline/activity log for an incident."""
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name="timeline", verbose_name=_("حادثه"))
    action = models.CharField(max_length=100, verbose_name=_("اقدام"))
    description = models.TextField(verbose_name=_("توضیحات"))
    user = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, verbose_name=_("کاربر"))
    old_value = models.TextField(blank=True, default="", verbose_name=_("مقدار قبلی"))
    new_value = models.TextField(blank=True, default="", verbose_name=_("مقدار جدید"))
    metadata = models.JSONField(default=dict, blank=True, verbose_name=_("اطلاعات اضافی"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ"))

    class Meta:
        verbose_name = _("تایملاین حادثه")
        verbose_name_plural = _("تایملاین حوادث")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.action} - {self.incident.title[:30]}"


class IncidentAttachment(TenantAwareModel):
    """Files attached to an incident."""
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name="attachments", verbose_name=_("حادثه"))
    file = models.FileField(upload_to="incidents/%Y/%m/", verbose_name=_("فایل"))
    file_name = models.CharField(max_length=500, verbose_name=_("نام فایل"))
    file_size = models.IntegerField(default=0, verbose_name=_("اندازه فایل"))
    file_type = models.CharField(max_length=100, blank=True, default="", verbose_name=_("نوع فایل"))
    uploaded_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, verbose_name=_("بارگذاری شده توسط"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ"))

    class Meta:
        verbose_name = _("پیوست حادثه")
        verbose_name_plural = _("پیوست‌های حادثه")
        ordering = ["-created_at"]


class SLA(TenantAwareModel):
    """SLA definitions."""
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    code = models.SlugField(max_length=100, verbose_name=_("کد"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    category = models.CharField(max_length=30, choices=IncidentCategory.choices, verbose_name=_("دسته"))
    priority = models.CharField(max_length=20, choices=IncidentPriority.choices, verbose_name=_("اولویت"))

    # Response time
    response_time_minutes = models.IntegerField(verbose_name=_("زمان پاسخ (دقیقه)"))
    resolution_time_minutes = models.IntegerField(verbose_name=_("زمان رفع (دقیقه)"))

    # Business hours
    use_business_hours = models.BooleanField(default=False, verbose_name=_("ساعت کاری"))
    business_hours_start = models.TimeField(null=True, blank=True, verbose_name=_("شروع ساعت کاری"))
    business_hours_end = models.TimeField(null=True, blank=True, verbose_name=_("پایان ساعت کاری"))
    business_days = models.JSONField(default=list, blank=True, verbose_name=_("روزهای کاری"))

    # Escalation
    auto_escalate = models.BooleanField(default=False, verbose_name=_("سطح بالاتر خودکار"))
    escalate_after_minutes = models.IntegerField(default=0, verbose_name=_("سطح بالاتر بعد از (دقیقه)"))
    escalate_to_role = models.CharField(max_length=100, blank=True, default="", verbose_name=_("سطح بالاتر به نقش"))

    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))

    class Meta:
        verbose_name = "SLA"
        verbose_name_plural = "SLA‌ها"
        unique_together = [["tenant", "code"]]

    def __str__(self):
        return f"{self.name} ({self.get_priority_display()})"
