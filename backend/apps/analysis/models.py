
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class AnalysisType(models.TextChoices):
    PIVOT = "pivot", _("جدول محوری")
    AGGREGATION = "aggregation", _("تجمیع")
    TIMESERIES = "timeseries", _("سری زمانی")
    CROSS_TABLE = "cross_table", _("جدول متقاطع")
    SUMMARY = "summary", _("خلاصه")
    CUSTOM = "custom", _("سفارشی")


class Analysis(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    analysis_type = models.CharField(max_length=30, choices=AnalysisType.choices, default=AnalysisType.PIVOT, verbose_name=_("نوع تحلیل"))
    dataset = models.ForeignKey("warehouse.Dataset", on_delete=models.CASCADE, related_name="analyses", verbose_name=_("دیتاست"))
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات"))
    dimensions = models.JSONField(default=list, blank=True, verbose_name=_("ابعاد"))
    measures = models.JSONField(default=list, blank=True, verbose_name=_("معیارها"))
    filters = models.JSONField(default=dict, blank=True, verbose_name=_("فیلترها"))
    sort = models.JSONField(default=list, blank=True, verbose_name=_("مرتب‌سازی"))
    aggregations = models.JSONField(default=list, blank=True, verbose_name=_("تجمیع‌ها"))
    formatting = models.JSONField(default=dict, blank=True, verbose_name=_("فرمت‌بندی"))
    is_pinned = models.BooleanField(default=False, verbose_name=_("پین شده"))
    is_public = models.BooleanField(default=False, verbose_name=_("عمومی"))
    version = models.IntegerField(default=1, verbose_name=_("نسخه"))
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="analyses_created", verbose_name=_("ایجاد کننده"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("تحلیل")
        verbose_name_plural = _("تحلیل‌ها")
        ordering = ["-updated_at"]

    def __str__(self):
        return self.name


class AnalysisBookmark(TenantAwareModel):
    analysis = models.ForeignKey(Analysis, on_delete=models.CASCADE, related_name="bookmarks", verbose_name=_("تحلیل"))
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات"))
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, verbose_name=_("کاربر"))
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("نشانک تحلیل")
        verbose_name_plural = _("نشانک‌های تحلیل")
