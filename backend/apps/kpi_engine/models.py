
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel
from django.contrib.postgres.fields import JSONField


class KPIDefinition(TenantAwareModel):
    CATEGORIES = [("overall", _("کلی")), ("machine", _("دستگاه")), ("quality", _("کیفیت")),
                  ("production", _("تولید")), ("maintenance", _("نگهداری")), ("hr", _("منابع انسانی")),
                  ("safety", _("ایمنی")), ("energy", _("انرژی")), ("custom", _("سفارشی"))]
    name = models.CharField(max_length=255, verbose_name=_("نام KPI"))
    code = models.SlugField(max_length=100, verbose_name=_("کد"))
    category = models.CharField(max_length=20, choices=CATEGORIES, default="overall", verbose_name=_("دسته"))
    formula_expression = models.TextField(verbose_name=_("فرمول محاسبه"))
    unit = models.CharField(max_length=50, blank=True, default="", verbose_name=_("واحد"))
    target_value = models.FloatField(null=True, blank=True, verbose_name=_("مقدار هدف"))
    target_direction = models.CharField(max_length=10, choices=[("up", "↑"), ("down", "↓")], default="up", verbose_name=_("جهت هدف"))
    min_value = models.FloatField(null=True, blank=True); max_value = models.FloatField(null=True, blank=True)
    refresh_interval = models.CharField(max_length=20, default="5m", verbose_name=_("فاصله بروزرسانی"))
    decimal_places = models.IntegerField(default=2)
    is_active = models.BooleanField(default=True); is_builtin = models.BooleanField(default=False)
    description = models.TextField(blank=True, default="")
    class Meta: verbose_name = "KPI"; verbose_name_plural = "KPI‌ها"; unique_together = [["tenant", "code"]]
    def __str__(self): return f"{self.code} - {self.name}"


class KPIInstance(TenantAwareModel):
    ENTITY_TYPES = [("employee", _("پرسنل")), ("production_line", _("خط تولید")), ("machine", _("دستگاه")),
                    ("shift_date", _("شیفت")), ("product", _("محصول")), ("factory_site", _("کارخانه")),
                    ("work_order", _("سفارش تولید"))]
    kpi_definition = models.ForeignKey(KPIDefinition, on_delete=models.CASCADE, related_name="instances")
    entity_type = models.CharField(max_length=30, choices=ENTITY_TYPES)
    entity_id = models.UUIDField()
    current_value = models.FloatField(null=True, blank=True)
    previous_value = models.FloatField(null=True, blank=True)
    trend = models.CharField(max_length=10, choices=[("up", "↑"), ("down", "↓"), ("stable", "→")], null=True, blank=True)
    calculated_at = models.DateTimeField(auto_now=True)
    class Meta:
        verbose_name = _("نمونه KPI"); verbose_name_plural = _("نمونه‌های KPI")
        unique_together = [["tenant", "kpi_definition", "entity_type", "entity_id"]]
        indexes = [models.Index(fields=["entity_type", "entity_id"])]


class KPIHistory(models.Model):
    time = models.DateTimeField(primary_key=True)
    instance = models.ForeignKey(KPIInstance, on_delete=models.CASCADE, related_name="history")
    tenant = models.ForeignKey("tenants.Tenant", on_delete=models.CASCADE)
    value = models.FloatField()
    class Meta: managed = False; db_table = "kpi_history"; indexes = [models.Index(fields=["instance", "time"])]


class KPITarget(TenantAwareModel):
    kpi_definition = models.ForeignKey(KPIDefinition, on_delete=models.CASCADE, related_name="targets")
    entity_type = models.CharField(max_length=30, choices=KPIInstance.ENTITY_TYPES)
    entity_id = models.UUIDField()
    target_value = models.FloatField()
    min_value = models.FloatField(null=True, blank=True)
    max_value = models.FloatField(null=True, blank=True)
    period_start = models.DateField(); period_end = models.DateField()
    class Meta: verbose_name = _("هدف KPI"); verbose_name_plural = _("اهداف KPI")
