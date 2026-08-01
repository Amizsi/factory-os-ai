import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.core.models import TenantAwareModel


class RuleSeverity(models.TextChoices):
    DISASTER = "disaster", _("فاجعه")
    CRITICAL = "critical", _("بحرانی")
    HIGH = "high", _("بالا")
    MEDIUM = "medium", _("متوسط")
    LOW = "low", _("کم")
    INFO = "info", _("اطلاعاتی")


class RuleCategory(models.TextChoices):
    THRESHOLD = "threshold", _("آستانه")
    RATE_OF_CHANGE = "rate_of_change", _("نرخ تغییر")
    TREND = "trend", _("روند")
    DEVIATION = "deviation", _("انحراف")
    PREDICTION = "prediction", _("پیش‌بینی")
    ANOMALY = "anomaly", _("ناهنجاری")
    DISCONNECTED = "disconnected", _("قطع ارتباط")
    NO_DATA = "no_data", _("بدون داده")
    FORMULA = "formula", _("فرمول")
    SYSTEM = "system", _("سیستمی")
    SECURITY = "security", _("امنیتی")
    CUSTOM = "custom", _("سفارشی")


class RuleSource(models.TextChoices):
    PLC = "plc", "PLC"
    MQTT = "mqtt", "MQTT"
    TAG = "tag", "Tag"
    SENSOR = "sensor", "Sensor"
    MACHINE = "machine", "Machine"
    FORM = "form", "Form"
    CHART = "chart", "Chart"
    FORMULA = "formula", "Formula"
    API = "api", "API"
    WEBHOOK = "webhook", "Webhook"
    SYSTEM = "system", "System"
    SECURITY = "security", "Security"


class AlarmStatus(models.TextChoices):
    ACTIVE = "active", _("فعال")
    ACKNOWLEDGED = "acknowledged", _("تأیید شده")
    RESOLVED = "resolved", _("رفع شده")
    SHELVED = "shelved", _("به تعویق افتاده")
    ESCALATED = "escalated", _("سطح بالاتر")
    DISABLED = "disabled", _("غیرفعال")


class AlarmRule(TenantAwareModel):
    """A configurable alarm rule with conditions stored as JSON AST."""
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    code = models.SlugField(max_length=100, verbose_name=_("کد"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    category = models.CharField(max_length=30, choices=RuleCategory.choices, default=RuleCategory.THRESHOLD, verbose_name=_("دسته"))
    source = models.CharField(max_length=30, choices=RuleSource.choices, default=RuleSource.TAG, verbose_name=_("منبع"))
    source_id = models.CharField(max_length=255, blank=True, default="", verbose_name=_("شناسه منبع"))
    severity = models.CharField(max_length=20, choices=RuleSeverity.choices, default=RuleSeverity.MEDIUM, verbose_name=_("شدت"))
    priority = models.IntegerField(default=5, validators=[MinValueValidator(1), MaxValueValidator(10)], verbose_name=_("اولویت"))

    # Rule conditions stored as JSON AST
    # Format: {"operator": "AND", "conditions": [{"field": "value", "operator": ">", "value": 100}, ...]}
    # Nested groups supported: {"operator": "OR", "conditions": [{"group": {...}}, {"condition": {...}}]}
    conditions = models.JSONField(default=dict, verbose_name=_("شرایط (JSON AST)"))
    logic = models.TextField(blank=True, default="", verbose_name=_("منطق به صورت متن"))

    # Actions
    actions = models.JSONField(default=list, blank=True, verbose_name=_("اقدامات"))
    notify_roles = models.JSONField(default=list, blank=True, verbose_name=_("نقش‌های مطلع"))
    notify_users = models.JSONField(default=list, blank=True, verbose_name=_("کاربران مطلع"))
    lock_screen = models.BooleanField(default=False, verbose_name=_("قفل صفحه"))
    lock_module = models.CharField(max_length=100, blank=True, default="", verbose_name=_("قفل ماژول"))
    required_actions = models.JSONField(default=list, blank=True, verbose_name=_("اقدامات اجباری"))

    # Scheduling
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))
    is_template = models.BooleanField(default=False, verbose_name=_("الگو"))
    auto_resolve = models.BooleanField(default=True, verbose_name=_("رفع خودکار"))
    auto_resolve_seconds = models.IntegerField(default=300, verbose_name=_("زمان رفع خودکار (ثانیه)"))
    cooldown_seconds = models.IntegerField(default=60, verbose_name=_("فاصله بین هشدارها (ثانیه)"))
    debounce_seconds = models.IntegerField(default=0, verbose_name=_("تأخیر (Debounce) (ثانیه)"))

    # Effective period
    effective_start = models.TimeField(null=True, blank=True, verbose_name=_("شروع زمان مؤثر"))
    effective_end = models.TimeField(null=True, blank=True, verbose_name=_("پایان زمان مؤثر"))
    effective_days = models.JSONField(default=list, blank=True, verbose_name=_("روزهای مؤثر"))

    # Metadata
    version = models.IntegerField(default=1, verbose_name=_("نسخه"))
    last_triggered_at = models.DateTimeField(null=True, blank=True, verbose_name=_("آخرین فعال‌سازی"))
    trigger_count = models.IntegerField(default=0, verbose_name=_("تعداد فعال‌سازی"))
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="alarm_rules_created", verbose_name=_("ایجاد کننده"))
    updated_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="alarm_rules_updated", verbose_name=_("به‌روزرسانی کننده"))

    class Meta:
        verbose_name = _("قانون هشدار")
        verbose_name_plural = _("قوانین هشدار")
        ordering = ["-priority", "name"]
        unique_together = [["tenant", "code"]]
        indexes = [
            models.Index(fields=["tenant", "is_active"]),
            models.Index(fields=["severity", "is_active"]),
            models.Index(fields=["source", "source_id"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.get_severity_display()})"


class AlarmEvent(TenantAwareModel):
    """An actual alarm event firing."""
    rule = models.ForeignKey(AlarmRule, on_delete=models.CASCADE, related_name="events", verbose_name=_("قانون"))
    source = models.CharField(max_length=30, choices=RuleSource.choices, verbose_name=_("منبع"))
    source_id = models.CharField(max_length=255, blank=True, default="", verbose_name=_("شناسه منبع"))
    source_name = models.CharField(max_length=255, blank=True, default="", verbose_name=_("نام منبع"))
    severity = models.CharField(max_length=20, choices=RuleSeverity.choices, verbose_name=_("شدت"))
    priority = models.IntegerField(verbose_name=_("اولویت"))

    message = models.TextField(verbose_name=_("پیام"))
    details = models.JSONField(default=dict, blank=True, verbose_name=_("جزئیات"))
    current_value = models.CharField(max_length=255, blank=True, default="", verbose_name=_("مقدار فعلی"))
    threshold_value = models.CharField(max_length=255, blank=True, default="", verbose_name=_("مقدار آستانه"))
    unit = models.CharField(max_length=50, blank=True, default="", verbose_name=_("واحد"))

    status = models.CharField(max_length=20, choices=AlarmStatus.choices, default=AlarmStatus.ACTIVE, verbose_name=_("وضعیت"))
    acknowledged_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="alarm_events_acknowledged", verbose_name=_("تأیید شده توسط"))
    acknowledged_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ تأیید"))
    resolved_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="alarm_events_resolved", verbose_name=_("رفع شده توسط"))
    resolved_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ رفع"))
    resolved_note = models.TextField(blank=True, default="", verbose_name=_("یادداشت رفع"))
    escalated_to = models.CharField(max_length=255, blank=True, default="", verbose_name=_("سطح بالاتر ارسال به"))
    escalated_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ سطح بالاتر"))
    duration_seconds = models.IntegerField(null=True, blank=True, verbose_name=_("مدت (ثانیه)"))

    # For lock screen flow
    lock_screen_id = models.CharField(max_length=100, blank=True, default="", verbose_name=_("شناسه قفل صفحه"))
    lock_screen_resolved = models.BooleanField(default=False, verbose_name=_("قفل صفحه رفع شد"))
    lock_screen_resolved_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ رفع قفل"))

    fired_at = models.DateTimeField(auto_now_add=True, db_index=True, verbose_name=_("زمان فعال‌سازی"))

    class Meta:
        verbose_name = _("رویداد هشدار")
        verbose_name_plural = _("رویدادهای هشدار")
        ordering = ["-fired_at"]
        indexes = [
            models.Index(fields=["rule", "status"]),
            models.Index(fields=["severity", "status"]),
            models.Index(fields=["source", "source_id", "status"]),
            models.Index(fields=["tenant", "fired_at"]),
        ]

    def __str__(self):
        return f"[{self.get_severity_display()}] {self.message[:60]}"


class AlarmEscalation(TenantAwareModel):
    """Escalation levels for alarm rules."""
    rule = models.ForeignKey(AlarmRule, on_delete=models.CASCADE, related_name="escalations", verbose_name=_("قانون"))
    level = models.IntegerField(verbose_name=_("سطح"))
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    timeout_seconds = models.IntegerField(default=300, verbose_name=_("مهلت (ثانیه)"))
    notify_roles = models.JSONField(default=list, blank=True, verbose_name=_("نقش‌ها"))
    notify_users = models.JSONField(default=list, blank=True, verbose_name=_("کاربران"))
    notify_channels = models.JSONField(default=list, blank=True, verbose_name=_("کانال‌های اعلان"))
    actions = models.JSONField(default=list, blank=True, verbose_name=_("اقدامات"))
    lock_screen = models.BooleanField(default=False, verbose_name=_("قفل صفحه"))
    lock_module = models.CharField(max_length=100, blank=True, default="", verbose_name=_("قفل ماژول"))
    required_actions = models.JSONField(default=list, blank=True, verbose_name=_("اقدامات اجباری"))
    sort_order = models.IntegerField(default=0, verbose_name=_("ترتیب"))

    class Meta:
        verbose_name = _("سطح بالاتر هشدار")
        verbose_name_plural = _("سطوح بالاتر هشدار")
        ordering = ["rule", "level"]
        unique_together = [["rule", "level"]]

    def __str__(self):
        return f"{self.rule.name} → سطح {self.level}: {self.name}"


class AlarmShelve(TenantAwareModel):
    """Temporary shelving of alarms."""
    rule = models.ForeignKey(AlarmRule, on_delete=models.CASCADE, related_name="shelves", verbose_name=_("قانون"))
    shelved_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, verbose_name=_("به تعویق انداخته توسط"))
    reason = models.TextField(verbose_name=_("دلیل"))
    expires_at = models.DateTimeField(null=True, blank=True, verbose_name=_("انقضا"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ"))
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))

    class Meta:
        verbose_name = _("تعویق هشدار")
        verbose_name_plural = _("تعویق هشدارها")

    def __str__(self):
        return f"{self.rule.name} → {self.reason[:50]}"


class LockScreenSession(TenantAwareModel):
    """Lock screen sessions triggered by alarms."""
    alarm_event = models.ForeignKey(AlarmEvent, on_delete=models.CASCADE, related_name="lock_screens", verbose_name=_("رویداد هشدار"))
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="lock_screen_sessions", verbose_name=_("کاربر"))
    module = models.CharField(max_length=100, blank=True, default="", verbose_name=_("ماژول"))
    scope = models.CharField(max_length=20, choices=[("page", "صفحه"), ("module", "ماژول"), ("system", "سیستم")], default="page", verbose_name=_("محدوده"))
    is_resolved = models.BooleanField(default=False, verbose_name=_("رفع شد"))
    photo_required = models.BooleanField(default=False, verbose_name=_("عکس اجباری"))
    photo_url = models.URLField(blank=True, default="", verbose_name=_("آدرس عکس"))
    signature_required = models.BooleanField(default=False, verbose_name=_("امضا اجباری"))
    signature_url = models.URLField(blank=True, default="", verbose_name=_("آدرس امضا"))
    supervisor_required = models.BooleanField(default=False, verbose_name=_("تأیید سرپرست اجباری"))
    supervisor = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="lock_screen_approvals", verbose_name=_("سرپرست"))
    supervisor_approved_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ تأیید سرپرست"))
    qr_required = models.BooleanField(default=False, verbose_name=_("QR کد اجباری"))
    qr_scanned = models.BooleanField(default=False, verbose_name=_("QR اسکن شد"))
    note = models.TextField(blank=True, default="", verbose_name=_("یادداشت"))
    resolved_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ رفع"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ ایجاد"))

    class Meta:
        verbose_name = _("جلسه قفل صفحه")
        verbose_name_plural = _("جلسات قفل صفحه")
        ordering = ["-created_at"]

    def __str__(self):
        return f"Lock {self.scope}: {self.user} - {self.module or 'System'}"
