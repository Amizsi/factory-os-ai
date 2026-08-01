
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class DashboardTheme(models.TextChoices):
    LIGHT = "light", _("روشن")
    DARK = "dark", _("تاریک")
    AUTO = "auto", _("خودکار")
    CUSTOM = "custom", _("سفارشی")


class WidgetType(models.TextChoices):
    CHART = "chart", _("نمودار")
    TABLE = "table", _("جدول")
    KPI = "kpi", _("KPI")
    GAUGE = "gauge", _("گیج")
    CARD = "card", _("کارت")
    NUMBER = "number", _("عدد")
    IMAGE = "image", _("تصویر")
    VIDEO = "video", _("ویدیو")
    PDF = "pdf", _("PDF")
    MAP = "map", _("نقشه")
    CALENDAR = "calendar", _("تقویم")
    CLOCK = "clock", _("ساعت")
    TIMELINE = "timeline", _("جدول زمانی")
    ALARM_LIST = "alarm_list", _("لیست آلارم")
    MACHINE_STATUS = "machine_status", _("وضعیت ماشین")
    LIVE_VALUE = "live_value", _("مقدار زنده")
    HTML = "html", _("HTML")
    MARKDOWN = "markdown", _("مارک‌داون")
    IFRAME = "iframe", _("iframe")
    CUSTOM = "custom", _("سفارشی")
    RICH_TEXT = "rich_text", _("متن فرمت‌دار")
    PRODUCTION_STATUS = "production_status", _("وضعیت تولید")
    STREAMING = "streaming", _("پخش زنده")


class Dashboard(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    theme = models.CharField(max_length=20, choices=DashboardTheme.choices, default=DashboardTheme.LIGHT, verbose_name=_("تم"))
    layout = models.JSONField(default=list, blank=True, verbose_name=_("چیدمان"))
    columns = models.IntegerField(default=12, verbose_name=_("تعداد ستون"))
    row_height = models.IntegerField(default=100, verbose_name=_("ارتفاع ردیف"))
    is_fullscreen = models.BooleanField(default=False, verbose_name=_("تمام‌صفحه"))
    auto_refresh = models.IntegerField(default=0, verbose_name=_("به‌روزرسانی خودکار (ثانیه)"))
    is_pinned = models.BooleanField(default=False, verbose_name=_("پین شده"))
    is_template = models.BooleanField(default=False, verbose_name=_("قالب"))
    is_tv_mode = models.BooleanField(default=False, verbose_name=_("حالت تلویزیون"))
    version = models.IntegerField(default=1, verbose_name=_("نسخه"))
    background = models.CharField(max_length=50, blank=True, default="", verbose_name=_("پس‌زمینه"))
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="dashboards_created", verbose_name=_("ایجاد کننده"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("داشبورد")
        verbose_name_plural = _("داشبوردها")
        ordering = ["-updated_at"]

    def __str__(self):
        return self.name


class Widget(TenantAwareModel):
    dashboard = models.ForeignKey(Dashboard, on_delete=models.CASCADE, related_name="widgets", verbose_name=_("داشبورد"))
    widget_type = models.CharField(max_length=30, choices=WidgetType.choices, verbose_name=_("نوع ویجت"))
    title = models.CharField(max_length=255, verbose_name=_("عنوان"))
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات"))
    data_config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات داده"))
    position = models.JSONField(default=dict, verbose_name=_("موقعیت"))
    size = models.JSONField(default=dict, verbose_name=_("اندازه"))
    style = models.JSONField(default=dict, blank=True, verbose_name=_("استایل"))
    animation = models.BooleanField(default=True, verbose_name=_("انیمیشن"))
    refresh_interval = models.IntegerField(default=0, verbose_name=_("فاصله به‌روزرسانی"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("ویجت")
        verbose_name_plural = _("ویجت‌ها")
        ordering = ["dashboard", "id"]

    def __str__(self):
        return f"{self.dashboard.name} / {self.title}"


class DashboardVersion(TenantAwareModel):
    dashboard = models.ForeignKey(Dashboard, on_delete=models.CASCADE, related_name="versions", verbose_name=_("داشبورد"))
    version = models.IntegerField(verbose_name=_("نسخه"))
    layout = models.JSONField(verbose_name=_("چیدمان"))
    widgets = models.JSONField(default=list, blank=True, verbose_name=_("ویجت‌ها"))
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, verbose_name=_("ایجاد کننده"))
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("نسخه داشبورد")
        verbose_name_plural = _("نسخه‌های داشبورد")
        unique_together = [["dashboard", "version"]]
        ordering = ["-version"]
