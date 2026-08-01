import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class CAPAType(models.TextChoices):
    CORRECTIVE = "corrective", _("اقدام اصلاحی")
    PREVENTIVE = "preventive", _("اقدام پیشگیرانه")


class CAPAStatus(models.TextChoices):
    DRAFT = "draft", _("پیش‌نویس")
    OPEN = "open", _("باز")
    IN_PROGRESS = "in_progress", _("در حال انجام")
    REVIEW = "review", _("در حال بررسی")
    APPROVED = "approved", _("تأیید شده")
    IMPLEMENTED = "implemented", _("اجرا شده")
    VERIFIED = "verified", _("تأیید اثربخشی")
    CLOSED = "closed", _("بسته شده")
    CANCELLED = "cancelled", _("لغو شده")


class CAPAPriority(models.TextChoices):
    CRITICAL = "critical", _("بحرانی")
    HIGH = "high", _("بالا")
    MEDIUM = "medium", _("متوسط")
    LOW = "low", _("کم")


class CAPASource(models.TextChoices):
    INCIDENT = "incident", _("حادثه")
    AUDIT = "audit", _("بازرسی")
    COMPLAINT = "complaint", _("شکایت")
    OBSERVATION = "observation", _("مشاهده")
    TARGET = "target", _("هدف")
    IMPROVEMENT = "improvement", _("بهبود")
    OTHER = "other", _("سایر")


class CAPARequest(TenantAwareModel):
    """Corrective and Preventive Action request."""
    title = models.CharField(max_length=500, verbose_name=_("عنوان"))
    description = models.TextField(verbose_name=_("توضیحات"))
    capa_type = models.CharField(max_length=20, choices=CAPAType.choices, default=CAPAType.CORRECTIVE, verbose_name=_("نوع"))
    status = models.CharField(max_length=20, choices=CAPAStatus.choices, default=CAPAStatus.DRAFT, verbose_name=_("وضعیت"))
    priority = models.CharField(max_length=20, choices=CAPAPriority.choices, default=CAPAPriority.MEDIUM, verbose_name=_("اولویت"))
    source = models.CharField(max_length=20, choices=CAPASource.choices, default=CAPASource.INCIDENT, verbose_name=_("منبع"))

    # Related objects
    incident = models.ForeignKey("incidents.Incident", on_delete=models.SET_NULL, null=True, blank=True, related_name="capas", verbose_name=_("حادثه"))
    alarm_event = models.ForeignKey("alarms.AlarmEvent", on_delete=models.SET_NULL, null=True, blank=True, related_name="capas", verbose_name=_("رویداد هشدار"))

    # Problem description
    problem_description = models.TextField(verbose_name=_("شرح مشکل"))
    root_cause = models.TextField(blank=True, default="", verbose_name=_("علت ریشه‌ای"))
    root_cause_category = models.CharField(max_length=100, blank=True, default="", verbose_name=_("دسته علت ریشه‌ای"))

    # 5-Why analysis
    why1 = models.TextField(blank=True, default="", verbose_name=_("چرا ۱"))
    why2 = models.TextField(blank=True, default="", verbose_name=_("چرا ۲"))
    why3 = models.TextField(blank=True, default="", verbose_name=_("چرا ۳"))
    why4 = models.TextField(blank=True, default="", verbose_name=_("چرا ۴"))
    why5 = models.TextField(blank=True, default="", verbose_name=_("چرا ۵"))
    why_conclusion = models.TextField(blank=True, default="", verbose_name=_("نتیجه ۵ چرا"))

    # Fishbone (JSON)
    fishbone_data = models.JSONField(default=dict, blank=True, verbose_name=_("داده‌های استخوان ماهی"))

    # Action plan
    action_plan = models.TextField(blank=True, default="", verbose_name=_("برنامه اقدام"))
    proposed_actions = models.TextField(blank=True, default="", verbose_name=_("اقدامات پیشنهادی"))

    # Assignment
    assigned_to = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="capa_assigned", verbose_name=_("اختصاص داده شده به"))
    assigned_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ اختصاص"))

    # Deadlines
    target_date = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ هدف"))
    review_date = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ بررسی"))
    implemented_date = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ اجرا"))
    verified_date = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ تأیید اثربخشی"))
    closed_date = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ بسته شدن"))

    # Effectiveness
    effectiveness_score = models.IntegerField(null=True, blank=True, verbose_name=_("امتیاز اثربخشی"))
    effectiveness_notes = models.TextField(blank=True, default="", verbose_name=_("یادداشت اثربخشی"))
    is_effective = models.BooleanField(default=False, verbose_name=_("موثر است؟"))
    verification_method = models.CharField(max_length=255, blank=True, default="", verbose_name=_("روش تأیید"))

    # Cost
    estimated_cost = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True, verbose_name=_("هزینه تخمینی"))
    actual_cost = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True, verbose_name=_("هزینه واقعی"))
    savings = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True, verbose_name=_("صرفه‌جویی"))

    # Review
    reviewed_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="capa_reviewed", verbose_name=_("بررسی شده توسط"))
    reviewed_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ بررسی"))
    review_notes = models.TextField(blank=True, default="", verbose_name=_("یادداشت بررسی"))

    # Verification
    verified_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="capa_verified", verbose_name=_("تأیید شده توسط"))

    # Metadata
    tags = models.JSONField(default=list, blank=True, verbose_name=_("برچسب‌ها"))
    department = models.CharField(max_length=255, blank=True, default="", verbose_name=_("دپارتمان"))
    location = models.CharField(max_length=255, blank=True, default="", verbose_name=_("موقعیت"))
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="capa_created", verbose_name=_("ایجاد کننده"))

    class Meta:
        verbose_name = "CAPA"
        verbose_name_plural = "CAPA‌ها"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["tenant", "capa_type"]),
            models.Index(fields=["assigned_to", "status"]),
            models.Index(fields=["priority", "status"]),
        ]

    def __str__(self):
        return f"[{self.get_capa_type_display()}] {self.title[:60]}"


class CAPAAction(TenantAwareModel):
    """Individual action items within a CAPA."""
    capa = models.ForeignKey(CAPARequest, on_delete=models.CASCADE, related_name="actions", verbose_name=_("CAPA"))
    title = models.CharField(max_length=500, verbose_name=_("عنوان"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))

    status = models.CharField(max_length=20, choices=[
        ("open", "باز"), ("in_progress", "در حال انجام"),
        ("completed", "تکمیل شده"), ("cancelled", "لغو شده"),
    ], default="open", verbose_name=_("وضعیت"))

    assigned_to = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="capa_actions", verbose_name=_("اختصاص داده شده به"))
    due_date = models.DateTimeField(null=True, blank=True, verbose_name=_("مهلت"))
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ تکمیل"))
    completed_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="capa_actions_completed", verbose_name=_("تکمیل شده توسط"))
    notes = models.TextField(blank=True, default="", verbose_name=_("یادداشت‌ها"))
    sort_order = models.IntegerField(default=0, verbose_name=_("ترتیب"))

    class Meta:
        verbose_name = _("اقدام CAPA")
        verbose_name_plural = _("اقدامات CAPA")
        ordering = ["capa", "sort_order"]

    def __str__(self):
        return f"{self.capa.title[:30]} → {self.title[:40]}"


class CAPAAttachment(TenantAwareModel):
    """Files attached to a CAPA."""
    capa = models.ForeignKey(CAPARequest, on_delete=models.CASCADE, related_name="attachments", verbose_name=_("CAPA"))
    file = models.FileField(upload_to="capa/%Y/%m/", verbose_name=_("فایل"))
    file_name = models.CharField(max_length=500, verbose_name=_("نام فایل"))
    file_size = models.IntegerField(default=0, verbose_name=_("اندازه فایل"))
    file_type = models.CharField(max_length=100, blank=True, default="", verbose_name=_("نوع فایل"))
    uploaded_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, verbose_name=_("بارگذاری شده توسط"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ"))

    class Meta:
        verbose_name = _("پیوست CAPA")
        verbose_name_plural = _("پیوست‌های CAPA")
        ordering = ["-created_at"]


class CAPATimeline(TenantAwareModel):
    """Timeline/activity log for CAPA."""
    capa = models.ForeignKey(CAPARequest, on_delete=models.CASCADE, related_name="timeline", verbose_name=_("CAPA"))
    action = models.CharField(max_length=100, verbose_name=_("اقدام"))
    description = models.TextField(verbose_name=_("توضیحات"))
    user = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, verbose_name=_("کاربر"))
    old_value = models.TextField(blank=True, default="", verbose_name=_("مقدار قبلی"))
    new_value = models.TextField(blank=True, default="", verbose_name=_("مقدار جدید"))
    metadata = models.JSONField(default=dict, blank=True, verbose_name=_("اطلاعات اضافی"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ"))

    class Meta:
        verbose_name = _("تایملاین CAPA")
        verbose_name_plural = _("تایملاین CAPA")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.action} - {self.capa.title[:30]}"
