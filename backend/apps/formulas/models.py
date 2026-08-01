
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class FormulaCategory(models.TextChoices):
    ARITHMETIC = "arithmetic", _("حسابی")
    LOGICAL = "logical", _("منطقی")
    DATE = "date", _("تاریخ و زمان")
    STRING = "string", _("متنی")
    AGGREGATION = "aggregation", _("تجمیع")
    WINDOW = "window", _("پنجره‌ای")
    LOOKUP = "lookup", _("جستجو")
    STATISTICAL = "statistical", _("آماری")
    ALARM = "alarm", _("آلارم")
    CUSTOM = "custom", _("سفارشی")


class FormulaOutputType(models.TextChoices):
    COLUMN = "column", _("ستون جدید")
    TABLE = "table", _("جدول جدید")
    KPI = "kpi", _("KPI")
    CHART = "chart", _("نمودار")
    ALARM = "alarm", _("آلارم")
    FILTER = "filter", _("فیلتر")


class Formula(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    category = models.CharField(max_length=30, choices=FormulaCategory.choices, default=FormulaCategory.ARITHMETIC, verbose_name=_("دسته"))
    expression = models.TextField(verbose_name=_("عبارت فرمول"))
    output_type = models.CharField(max_length=20, choices=FormulaOutputType.choices, default=FormulaOutputType.COLUMN, verbose_name=_("نوع خروجی"))
    output_name = models.CharField(max_length=255, blank=True, default="", verbose_name=_("نام خروجی"))
    dataset = models.ForeignKey("warehouse.Dataset", on_delete=models.CASCADE, null=True, blank=True, related_name="formulas", verbose_name=_("دیتاست"))
    parameters = models.JSONField(default=list, blank=True, verbose_name=_("پارامترها"))
    tags = models.JSONField(default=list, blank=True, verbose_name=_("برچسب‌ها"))
    is_builtin = models.BooleanField(default=False, verbose_name=_("داخلی"))
    is_published = models.BooleanField(default=False, verbose_name=_("منتشر شده"))
    version = models.IntegerField(default=1, verbose_name=_("نسخه"))
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, verbose_name=_("ایجاد کننده"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("فرمول")
        verbose_name_plural = _("فرمول‌ها")
        ordering = ["category", "name"]

    def __str__(self):
        return self.name


class FormulaFunction(models.Model):
    'Built-in formula functions catalog.'
    name = models.CharField(max_length=100, unique=True, verbose_name=_("نام تابع"))
    category = models.CharField(max_length=30, choices=FormulaCategory.choices, verbose_name=_("دسته"))
    description = models.TextField(verbose_name=_("توضیحات"))
    syntax = models.CharField(max_length=500, verbose_name=_("نحوه استفاده"))
    example = models.TextField(blank=True, default="", verbose_name=_("مثال"))
    parameters = models.JSONField(default=list, blank=True, verbose_name=_("پارامترها"))
    return_type = models.CharField(max_length=50, verbose_name=_("نوع خروجی"))
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = _("تابع فرمول")
        verbose_name_plural = _("توابع فرمول")
        ordering = ["category", "name"]

    def __str__(self):
        return self.name
