
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class ChartType(models.TextChoices):
    LINE = "line", _("خطی")
    SPLINE = "spline", _("اسپلاین")
    AREA = "area", _("ناحیه‌ای")
    STACKED_AREA = "stacked_area", _("ناحیه‌ای انباشته")
    COLUMN = "column", _("میله‌ای عمودی")
    BAR = "bar", _("میله‌ای افقی")
    STACKED_BAR = "stacked_bar", _("میله‌ای انباشته")
    PIE = "pie", _("دایره‌ای")
    DONUT = "donut", _("دونات")
    GAUGE = "gauge", _("گِیج")
    RADAR = "radar", _("رادار")
    POLAR = "polar", _("قطبی")
    SCATTER = "scatter", _("پراکندگی")
    BUBBLE = "bubble", _("حبابی")
    HEATMAP = "heatmap", _("نقشه حرارتی")
    TREEMAP = "treemap", _("درختی")
    SUNBURST = "sunburst", _("خورشیدی")
    HISTOGRAM = "histogram", _("هیستوگرام")
    CANDLESTICK = "candlestick", _("شمعی")
    BOXPLOT = "boxplot", _("جعبه‌ای")
    WATERFALL = "waterfall", _("آبشاری")
    FUNNEL = "funnel", _("قیفی")
    SANKEY = "sankey", _("سانکی")
    TIMELINE = "timeline", _("زمان‌خط")
    CALENDAR = "calendar", _("تقویمی")
    CONTROL = "control", _("کنترلی")
    PARETO = "pareto", _("پارتو")
    GANTT = "gantt", _("گانت")
    NETWORK = "network", _("شبکه")
    CHORD = "chord", _("آکورد")
    SCATTER3D = "scatter3d", _("پراکندگی سه‌بعدی")
    SURFACE3D = "surface3d", _("سطح سه‌بعدی")
    LIVE_LINE = "live_line", _("خطی زنده")
    LIVE_GAUGE = "live_gauge", _("گِیج زنده")


class Chart(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    chart_type = models.CharField(max_length=30, choices=ChartType.choices, default=ChartType.LINE, verbose_name=_("نوع نمودار"))
    dataset = models.ForeignKey("warehouse.Dataset", on_delete=models.CASCADE, related_name="charts", verbose_name=_("دیتاست"))
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات نمودار"))
    series = models.JSONField(default=list, blank=True, verbose_name=_("سری‌ها"))
    dimensions = models.JSONField(default=list, blank=True, verbose_name=_("ابعاد"))
    filters = models.JSONField(default=dict, blank=True, verbose_name=_("فیلترها"))
    color_scheme = models.CharField(max_length=50, blank=True, default="", verbose_name=_("طرح رنگ"))
    animation = models.BooleanField(default=True, verbose_name=_("انیمیشن"))
    interactive = models.BooleanField(default=True, verbose_name=_("تعاملی"))
    auto_refresh = models.IntegerField(default=0, verbose_name=_("به‌روزرسانی خودکار (ثانیه)"))
    thumbnail = models.URLField(blank=True, default="", verbose_name=_("تصویر بندانگشتی"))
    is_pinned = models.BooleanField(default=False, verbose_name=_("پین شده"))
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, verbose_name=_("ایجاد کننده"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("نمودار")
        verbose_name_plural = _("نمودارها")
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.name} ({self.get_chart_type_display()})"
