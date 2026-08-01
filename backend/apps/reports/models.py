
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class ReportFormat(models.TextChoices):
    PDF = "pdf", _("PDF")
    EXCEL = "xlsx", _("Excel")
    CSV = "csv", _("CSV")
    HTML = "html", _("HTML")
    JSON = "json", _("JSON")
    IMAGE = "image", _("تصویر")


class ReportSchedule(models.TextChoices):
    NONE = "none", _("بدون زمانبندی")
    HOURLY = "hourly", _("ساعتی")
    DAILY = "daily", _("روزانه")
    WEEKLY = "weekly", _("هفتگی")
    MONTHLY = "monthly", _("ماهانه")
    QUARTERLY = "quarterly", _("سه ماهه")
    YEARLY = "yearly", _("سالیانه")
    CUSTOM = "custom", _("سفارشی")


class Report(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    category = models.CharField(max_length=100, blank=True, default="", verbose_name=_("دسته‌بندی"))
    report_type = models.CharField(max_length=50, default="custom", verbose_name=_("نوع گزارش"))
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات"))
    datasets = models.JSONField(default=list, blank=True, verbose_name=_("دیتاست‌ها"))
    charts = models.JSONField(default=list, blank=True, verbose_name=_("نمودارها"))
    tables = models.JSONField(default=list, blank=True, verbose_name=_("جدول‌ها"))
    filters = models.JSONField(default=dict, blank=True, verbose_name=_("فیلترها"))
    formatting = models.JSONField(default=dict, blank=True, verbose_name=_("فرمت‌بندی"))
    
    # Delivery
    format = models.CharField(max_length=20, choices=ReportFormat.choices, default=ReportFormat.PDF, verbose_name=_("فرمت خروجی"))
    schedule = models.CharField(max_length=20, choices=ReportSchedule.choices, default=ReportSchedule.NONE, verbose_name=_("زمانبندی"))
    cron_expression = models.CharField(max_length=100, blank=True, default="", verbose_name=_("عبارت کرون"))
    recipients = models.JSONField(default=list, blank=True, verbose_name=_("دریافت‌کنندگان"))
    
    # Status
    is_published = models.BooleanField(default=False, verbose_name=_("منتشر شده"))
    last_generated_at = models.DateTimeField(null=True, blank=True, verbose_name=_("آخرین تولید"))
    next_run_at = models.DateTimeField(null=True, blank=True, verbose_name=_("اجرای بعدی"))
    version = models.IntegerField(default=1, verbose_name=_("نسخه"))
    
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, verbose_name=_("ایجاد کننده"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("گزارش")
        verbose_name_plural = _("گزارش‌ها")
        ordering = ["-updated_at"]

    def __str__(self):
        return self.name


class ReportExecution(TenantAwareModel):
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name="executions", verbose_name=_("گزارش"))
    status = models.CharField(max_length=20, default="pending", verbose_name=_("وضعیت"))
    started_at = models.DateTimeField(auto_now_add=True, verbose_name=_("زمان شروع"))
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name=_("زمان پایان"))
    duration_seconds = models.IntegerField(null=True, blank=True, verbose_name=_("مدت (ثانیه)"))
    output_url = models.URLField(blank=True, default="", verbose_name=_("آدرس خروجی"))
    output_size = models.BigIntegerField(null=True, blank=True, verbose_name=_("حجم خروجی (بایت)"))
    error_message = models.TextField(blank=True, default="", verbose_name=_("پیام خطا"))
    triggered_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, verbose_name=_("اجرا شده توسط"))

    class Meta:
        verbose_name = _("اجرای گزارش")
        verbose_name_plural = _("اجراهای گزارش")
        ordering = ["-started_at"]


class ReportTemplate(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    category = models.CharField(max_length=100, blank=True, default="", verbose_name=_("دسته‌بندی"))
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات"))
    is_system = models.BooleanField(default=False, verbose_name=_("سیستمی"))
    thumbnail = models.URLField(blank=True, default="", verbose_name=_("تصویر"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("قالب گزارش")
        verbose_name_plural = _("قالب‌های گزارش")
