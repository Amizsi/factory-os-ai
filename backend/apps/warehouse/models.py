
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class SourceType(models.TextChoices):
    PLC = "plc", _("PLC")
    FORM = "form", _("فرم")
    CSV = "csv", _("CSV")
    API = "api", _("API")
    MANUAL = "manual", _("دستی")
    CALCULATED = "calculated", _("محاسباتی")


class DatasetType(models.TextChoices):
    TABLE = "table", _("جدول")
    VIRTUAL = "virtual", _("مجازی")
    CALCULATED = "calculated", _("محاسباتی")
    MATERIALIZED_VIEW = "materialized_view", _("نمایه مادی شده")
    SNAPSHOT = "snapshot", _("Snapshot")
    ARCHIVE = "archive", _("بایگانی")


class DataSource(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    source_type = models.CharField(max_length=20, choices=SourceType.choices, verbose_name=_("نوع منبع"))
    plc = models.ForeignKey("plcs.PLC", on_delete=models.SET_NULL, null=True, blank=True, related_name="data_sources", verbose_name=_("PLC"))
    form = models.ForeignKey("forms.Form", on_delete=models.SET_NULL, null=True, blank=True, related_name="data_sources", verbose_name=_("فرم"))
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات"))
    refresh_interval = models.IntegerField(null=True, blank=True, verbose_name=_("فاصله به‌روزرسانی (ثانیه)"))
    last_sync_at = models.DateTimeField(null=True, blank=True, verbose_name=_("آخرین همگام‌سازی"))
    sync_status = models.CharField(max_length=20, default="idle", verbose_name=_("وضعیت همگام‌سازی"))
    schema_definition = models.JSONField(default=dict, blank=True, verbose_name=_("تعریف شِما"))
    row_count = models.BigIntegerField(default=0, verbose_name=_("تعداد ردیف"))
    size_bytes = models.BigIntegerField(default=0, verbose_name=_("حجم (بایت)"))
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("منبع داده")
        verbose_name_plural = _("منابع داده")
        ordering = ["name"]

    def __str__(self):
        return self.name


class Dataset(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    dataset_type = models.CharField(max_length=30, choices=DatasetType.choices, default=DatasetType.TABLE, verbose_name=_("نوع دیتاست"))
    source = models.ForeignKey(DataSource, on_delete=models.SET_NULL, null=True, blank=True, related_name="datasets", verbose_name=_("منبع"))
    source_table = models.CharField(max_length=255, blank=True, default="", verbose_name=_("جدول منبع"))
    definition = models.JSONField(default=dict, blank=True, verbose_name=_("تعریف"))
    columns = models.JSONField(default=list, blank=True, verbose_name=_("ستون‌ها"))
    relationships = models.JSONField(default=list, blank=True, verbose_name=_("روابط"))
    cache_enabled = models.BooleanField(default=True, verbose_name=_("کش فعال"))
    cache_ttl = models.IntegerField(default=300, verbose_name=_("مدت کش (ثانیه)"))
    is_published = models.BooleanField(default=False, verbose_name=_("منتشر شده"))
    tags = models.JSONField(default=list, blank=True, verbose_name=_("برچسب‌ها"))
    version = models.IntegerField(default=1, verbose_name=_("نسخه"))
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="datasets_created", verbose_name=_("ایجاد کننده"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("دیتاست")
        verbose_name_plural = _("دیتاست‌ها")
        ordering = ["name"]

    def __str__(self):
        return self.name


class SavedQuery(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    dataset = models.ForeignKey(Dataset, on_delete=models.CASCADE, related_name="saved_queries", verbose_name=_("دیتاست"))
    query_type = models.CharField(max_length=30, default="select", verbose_name=_("نوع کوئری"))
    query_config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات کوئری"))
    filters = models.JSONField(default=dict, blank=True, verbose_name=_("فیلترها"))
    sort = models.JSONField(default=list, blank=True, verbose_name=_("مرتب‌سازی"))
    aggregations = models.JSONField(default=list, blank=True, verbose_name=_("تجمیع‌ها"))
    is_default = models.BooleanField(default=False, verbose_name=_("پیش‌فرض"))
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, verbose_name=_("ایجاد کننده"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("کوئری ذخیره شده")
        verbose_name_plural = _("کوئری‌های ذخیره شده")

    def __str__(self):
        return self.name
