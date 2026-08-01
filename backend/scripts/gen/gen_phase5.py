"""
FactoryOS Phase 5 — AI Analytics Engine
Generates: 8 Django apps + settings/urls + 22 frontend pages
"""
import os, sys

sys.path.insert(0, r"C:\Users\EXOLAP\Desktop\home made\factoryos_v2")
BASE = r"C:\Users\EXOLAP\Desktop\home made\factoryos_v2"
APPS = os.path.join(BASE, "apps")
F = os.path.join(BASE, "frontend", "src", "app")

# ════════════════════════════════════════════════════════════════
# APP DEFINITIONS
# ════════════════════════════════════════════════════════════════

APPS_CONFIG = [
    {
        "name": "ai_providers",
        "verbose": "AI Providers",
        "viewsets": ["ProviderViewSet"],
        "models": ["Provider"],
        "endpoints": ["providers"],
        "extra_views": ["ProviderTestView", "ProviderHealthCheckView"],
    },
    {
        "name": "ai_analytics",
        "verbose": "AI Analytics",
        "viewsets": ["AnalysisViewSet"],
        "models": ["Analysis"],
        "endpoints": ["analyses"],
        "extra_views": [],
    },
    {
        "name": "ai_copilot",
        "verbose": "AI Copilot",
        "viewsets": ["ChatSessionViewSet", "ChatMessageViewSet"],
        "models": ["ChatSession", "ChatMessage"],
        "endpoints": ["chat-sessions", "chat-messages"],
        "extra_views": [],
    },
    {
        "name": "ai_predictions",
        "verbose": "AI Predictions",
        "viewsets": ["PredictionModelViewSet", "PredictionResultViewSet"],
        "models": ["PredictionModel", "PredictionResult"],
        "endpoints": ["prediction-models", "prediction-results"],
        "extra_views": [],
    },
    {
        "name": "ai_rca",
        "verbose": "AI Root Cause Analysis",
        "viewsets": ["RCAAnalysisViewSet"],
        "models": ["RCAAnalysis"],
        "endpoints": ["rca-analyses"],
        "extra_views": [],
    },
    {
        "name": "export_center",
        "verbose": "Export Center",
        "viewsets": ["ExportJobViewSet", "ExportTemplateViewSet"],
        "models": ["ExportJob", "ExportTemplate"],
        "endpoints": ["export-jobs", "export-templates"],
        "extra_views": [],
    },
    {
        "name": "report_engine",
        "verbose": "Report Engine",
        "viewsets": ["ReportTemplateViewSet", "ReportScheduleViewSet"],
        "models": ["ReportTemplate", "ReportSchedule"],
        "endpoints": ["report-templates", "report-schedules"],
        "extra_views": [],
    },
    {
        "name": "share_center",
        "verbose": "Share Center",
        "viewsets": ["ShareLinkViewSet"],
        "models": ["ShareLink"],
        "endpoints": ["share-links"],
        "extra_views": [],
    },
]

# ════════════════════════════════════════════════════════════════
# FILE GENERATORS
# ════════════════════════════════════════════════════════════════


def gen_apps_config():
    return """
import django.apps


class AiProvidersConfig(django.apps.AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.ai_providers"
    verbose_name = "AI Providers"


class AiAnalyticsConfig(django.apps.AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.ai_analytics"
    verbose_name = "AI Analytics"


class AiCopilotConfig(django.apps.AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.ai_copilot"
    verbose_name = "AI Copilot"


class AiPredictionsConfig(django.apps.AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.ai_predictions"
    verbose_name = "AI Predictions"


class AiRcaConfig(django.apps.AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.ai_rca"
    verbose_name = "AI Root Cause Analysis"


class ExportCenterConfig(django.apps.AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.export_center"
    verbose_name = "Export Center"


class ReportEngineConfig(django.apps.AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.report_engine"
    verbose_name = "Report Engine"


class ShareCenterConfig(django.apps.AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.share_center"
    verbose_name = "Share Center"
"""


def gen_init(app_name):
    return "# " + app_name + "\n"


def gen_apps(app_name, verbose_name):
    return f"""
from django.apps import AppConfig


class {app_name.title().replace('_', '')}Config(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.{app_name}"
    verbose_name = "{verbose_name}"
"""


def gen_models_all():
    return r"""# Phase 5 — AI Analytics Engine Models
import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _


class TimestampMixin(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class TenantMixin(TimestampMixin):
    tenant = models.ForeignKey("tenants.Tenant", on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        abstract = True


# ─── AI Providers ───────────────────────────────────────────
class Provider(TenantMixin):
    PROVIDER_TYPES = [
        ("openai", "OpenAI"),
        ("claude", "Anthropic Claude"),
        ("gemini", "Google Gemini"),
        ("deepseek", "DeepSeek"),
        ("qwen", "Qwen"),
        ("mistral", "Mistral AI"),
        ("llama", "Meta Llama"),
        ("ollama", "Ollama"),
        ("azure_openai", "Azure OpenAI"),
        ("openrouter", "OpenRouter"),
        ("together", "Together AI"),
        ("groq", "Groq"),
        ("huggingface", "HuggingFace"),
        ("local", "Local / Private"),
    ]
    name = models.CharField(max_length=200, verbose_name=_("نام"))
    provider_type = models.CharField(max_length=50, choices=PROVIDER_TYPES, verbose_name=_("نوع"))
    base_url = models.URLField(max_length=500, blank=True, null=True, verbose_name=_("Base URL"))
    api_key_encrypted = models.TextField(blank=True, null=True, verbose_name=_("API Key (Encrypted)"))
    models = models.JSONField(default=list, blank=True, verbose_name=_("مدل‌ها"))
    default_model = models.CharField(max_length=100, blank=True, null=True, verbose_name=_("مدل پیش‌فرض"))
    version = models.CharField(max_length=50, blank=True, null=True, verbose_name=_("نسخه"))
    region = models.CharField(max_length=100, blank=True, null=True, verbose_name=_("منطقه"))
    cost_per_1k_input = models.DecimalField(max_digits=10, decimal_places=6, default=0, verbose_name=_("هزینه ورودی"))
    cost_per_1k_output = models.DecimalField(max_digits=10, decimal_places=6, default=0, verbose_name=_("هزینه خروجی"))
    priority = models.IntegerField(default=0, verbose_name=_("اولویت"))
    is_fallback = models.BooleanField(default=False, verbose_name=_("Fallback"))
    retry_count = models.IntegerField(default=3, verbose_name=_("تعداد تلاش مجدد"))
    retry_delay_ms = models.IntegerField(default=1000, verbose_name=_("تأخیر تلاش مجدد"))
    quota_limit = models.BigIntegerField(null=True, blank=True, verbose_name=_("محدودیت سهمیه"))
    quota_period = models.CharField(max_length=20, default="monthly", verbose_name=_("دوره سهمیه"))
    rate_limit_rpm = models.IntegerField(null=True, blank=True, verbose_name=_("محدودیت نرخ (RPM)"))
    rate_limit_tpm = models.IntegerField(null=True, blank=True, verbose_name=_("محدودیت نرخ (TPM)"))
    health_check_url = models.URLField(max_length=500, blank=True, null=True, verbose_name=_("URL بررسی سلامت"))
    health_check_interval = models.IntegerField(default=300, verbose_name=_("فاصله بررسی سلامت"))
    status = models.CharField(max_length=20, default="active", choices=[("active", _("فعال")), ("inactive", _("غیرفعال")), ("error", _("خطا"))], verbose_name=_("وضعیت"))
    last_health_check = models.DateTimeField(null=True, blank=True, verbose_name=_("آخرین بررسی سلامت"))
    last_health_check_ok = models.BooleanField(null=True, blank=True, verbose_name=_("نتیجه بررسی سلامت"))
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))

    class Meta:
        ordering = ["priority", "name"]
        verbose_name = _("ارائه‌دهنده AI")
        verbose_name_plural = _("ارائه‌دهندگان AI")

    def __str__(self):
        return f"{self.name} ({self.get_provider_type_display()})"


# ─── AI Analytics ────────────────────────────────────────────
class Analysis(TenantMixin):
    ANALYSIS_TYPES = [
        ("internal", _("تحلیل داخلی")),
        ("ai", _("تحلیل هوش مصنوعی")),
        ("hybrid", _("ترکیبی")),
    ]
    OPERATIONS = [
        ("summary", _("خلاصه")),
        ("stats", _("آمار")),
        ("aggregation", _("تجمع")),
        ("grouping", _("گروه‌بندی")),
        ("sorting", _("مرتب‌سازی")),
        ("filtering", _("فیلتر")),
        ("correlation", _("همبستگی")),
        ("comparison", _("مقایسه")),
        ("ranking", _("رتبه‌بندی")),
        ("trend", _("روند")),
        ("forecast", _("پیش‌بینی")),
        ("variance", _("واریانس")),
        ("distribution", _("توزیع")),
        ("outlier", _("نقطه پرت")),
        ("anomaly", _("ناهنجاری")),
        ("moving_average", _("میانگین متحرک")),
        ("percent", _("درصد")),
        ("ratio", _("نسبت")),
        ("top", _("برترین")),
        ("bottom", _("پایین‌ترین")),
        ("growth", _("رشد")),
        ("decline", _("کاهش")),
        ("seasonality", _("فصلی")),
        ("pivot", _("Pivot")),
        ("kpi_analysis", _("تحلیل KPI")),
        ("benchmark", _("Benchmark")),
        ("drill_down", _("Drill Down")),
        ("drill_through", _("Drill Through")),
        ("cross_analysis", _("تحلیل متقاطع")),
    ]
    user = models.ForeignKey("users.User", on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_("کاربر"))
    factory = models.ForeignKey("organizations.Factory", on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_("کارخانه"))
    analysis_type = models.CharField(max_length=20, choices=ANALYSIS_TYPES, default="internal", verbose_name=_("نوع تحلیل"))
    operation = models.CharField(max_length=30, choices=OPERATIONS, verbose_name=_("عملیات"))
    data_source = models.CharField(max_length=200, blank=True, null=True, verbose_name=_("منبع داده"))
    query_params = models.JSONField(default=dict, blank=True, verbose_name=_("پارامترهای查询"))
    result_summary = models.TextField(blank=True, null=True, verbose_name=_("خلاصه نتیجه"))
    result_data = models.JSONField(default=dict, blank=True, verbose_name=_("داده نتیجه"))
    chart_config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات نمودار"))
    explanation = models.TextField(blank=True, null=True, verbose_name=_("توضیح"))
    confidence = models.DecimalField(max_digits=5, decimal_places=4, null=True, blank=True, verbose_name=_("میزان اطمینان"))
    execution_time_ms = models.IntegerField(null=True, blank=True, verbose_name=_("زمان اجرا"))
    status = models.CharField(max_length=20, default="completed", verbose_name=_("وضعیت"))
    metadata = models.JSONField(default=dict, blank=True, verbose_name=_("فراداده"))

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("تحلیل")
        verbose_name_plural = _("تحلیل‌ها")

    def __str__(self):
        return f"{self.get_operation_display()} - {self.created_at}"


# ─── AI Copilot ──────────────────────────────────────────────
class ChatSession(TenantMixin):
    user = models.ForeignKey("users.User", on_delete=models.CASCADE, related_name="ai_chat_sessions", verbose_name=_("کاربر"))
    factory = models.ForeignKey("organizations.Factory", on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_("کارخانه"))
    title = models.CharField(max_length=200, blank=True, null=True, verbose_name=_("عنوان"))
    context_page = models.CharField(max_length=200, blank=True, null=True, verbose_name=_("صفحه زمینه"))
    context_entity_type = models.CharField(max_length=50, blank=True, null=True, verbose_name=_("نوع موجودیت"))
    context_entity_id = models.UUIDField(null=True, blank=True, verbose_name=_("شناسه موجودیت"))
    total_messages = models.IntegerField(default=0, verbose_name=_("تعداد پیام‌ها"))
    total_tokens = models.IntegerField(default=0, verbose_name=_("تعداد توکن‌ها"))
    total_cost = models.DecimalField(max_digits=12, decimal_places=6, default=0, verbose_name=_("هزینه کل"))
    is_pinned = models.BooleanField(default=False, verbose_name=_("نشان شده"))
    tags = models.JSONField(default=list, blank=True, verbose_name=_("برچسب‌ها"))

    class Meta:
        ordering = ["-updated_at"]
        verbose_name = _("جلسه چت")
        verbose_name_plural = _("جلسات چت")

    def __str__(self):
        return self.title or f"Chat {self.id}"


class ChatMessage(TimestampMixin):
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name="messages", verbose_name=_("جلسه"))
    role = models.CharField(max_length=20, choices=[("user", _("کاربر")), ("assistant", _("دستیار")), ("system", _("سیستم")), ("tool", _("ابزار"))], verbose_name=_("نقش"))
    content = models.TextField(verbose_name=_("محتوا"))
    intent = models.CharField(max_length=50, blank=True, null=True, verbose_name=_("قصد"))
    provider_used = models.CharField(max_length=50, blank=True, null=True, verbose_name=_("ارائه‌دهنده"))
    model_used = models.CharField(max_length=100, blank=True, null=True, verbose_name=_("مدل"))
    tokens_input = models.IntegerField(default=0, verbose_name=_("توکن ورودی"))
    tokens_output = models.IntegerField(default=0, verbose_name=_("توکن خروجی"))
    cost = models.DecimalField(max_digits=12, decimal_places=6, default=0, verbose_name=_("هزینه"))
    latency_ms = models.IntegerField(default=0, verbose_name=_("تأخیر"))
    data_sources = models.JSONField(default=list, blank=True, verbose_name=_("منابع داده"))
    charts = models.JSONField(default=list, blank=True, verbose_name=_("نمودارها"))
    files = models.JSONField(default=list, blank=True, verbose_name=_("فایل‌ها"))
    metadata = models.JSONField(default=dict, blank=True, verbose_name=_("فراداده"))
    created_at = created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        verbose_name = _("پیام چت")
        verbose_name_plural = _("پیام‌های چت")

    def __str__(self):
        return f"{self.role}: {self.content[:50]}..."


# ─── AI Predictions ─────────────────────────────────────────
class PredictionModel(TenantMixin):
    MODEL_TYPES = [
        ("forecast", _("پیش‌بینی")),
        ("anomaly", _("ناهنجاری")),
        ("classification", _("طبقه‌بندی")),
        ("regression", _("رگرسیون")),
    ]
    name = models.CharField(max_length=200, verbose_name=_("نام"))
    model_type = models.CharField(max_length=30, choices=MODEL_TYPES, verbose_name=_("نوع مدل"))
    target_metric = models.CharField(max_length=100, blank=True, null=True, verbose_name=_("معیار هدف"))
    features = models.JSONField(default=list, blank=True, verbose_name=_("ویژگی‌ها"))
    algorithm = models.CharField(max_length=100, blank=True, null=True, verbose_name=_("الگوریتم"))
    training_params = models.JSONField(default=dict, blank=True, verbose_name=_("پارامترهای آموزش"))
    training_data_range = models.JSONField(default=dict, blank=True, verbose_name=_("محدوده داده آموزش"))
    accuracy = models.DecimalField(max_digits=5, decimal_places=4, null=True, blank=True, verbose_name=_("دقت"))
    last_trained_at = models.DateTimeField(null=True, blank=True, verbose_name=_("آخرین آموزش"))
    next_training_at = models.DateTimeField(null=True, blank=True, verbose_name=_("آموزش بعدی"))
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))
    version = models.IntegerField(default=1, verbose_name=_("نسخه"))
    metadata = models.JSONField(default=dict, blank=True, verbose_name=_("فراداده"))

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("مدل پیش‌بینی")
        verbose_name_plural = _("مدل‌های پیش‌بینی")

    def __str__(self):
        return self.name


class PredictionResult(TenantMixin):
    model = models.ForeignKey(PredictionModel, on_delete=models.CASCADE, related_name="results", verbose_name=_("مدل"))
    factory = models.ForeignKey("organizations.Factory", on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_("کارخانه"))
    prediction_date = models.DateField(verbose_name=_("تاریخ پیش‌بینی"))
    predicted_value = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True, verbose_name=_("مقدار پیش‌بینی"))
    actual_value = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True, verbose_name=_("مقدار واقعی"))
    lower_bound = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True, verbose_name=_("کران پایین"))
    upper_bound = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True, verbose_name=_("کران بالا"))
    confidence = models.DecimalField(max_digits=5, decimal_places=4, null=True, blank=True, verbose_name=_("میزان اطمینان"))
    features_used = models.JSONField(default=dict, blank=True, verbose_name=_("ویژگی‌های استفاده شده"))
    is_validated = models.BooleanField(default=False, verbose_name=_("تأیید شده"))
    validated_by = models.ForeignKey("users.User", on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_("تأییدکننده"))

    class Meta:
        ordering = ["-prediction_date"]
        verbose_name = _("نتیجه پیش‌بینی")
        verbose_name_plural = _("نتایج پیش‌بینی")


# ─── Root Cause Analysis ─────────────────────────────────────
class RCAAnalysis(TenantMixin):
    METHODS = [
        ("5whys", _("پنج چرا")),
        ("fishbone", _("استخوان ماهی")),
        ("correlation", _("همبستگی")),
        ("timeline", _("جدول زمانی")),
        ("anomaly", _("ناهنجاری")),
    ]
    user = models.ForeignKey("users.User", on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_("کاربر"))
    factory = models.ForeignKey("organizations.Factory", on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_("کارخانه"))
    title = models.CharField(max_length=200, verbose_name=_("عنوان"))
    problem_statement = models.TextField(blank=True, null=True, verbose_name=_("بیان مسئله"))
    entity_type = models.CharField(max_length=50, blank=True, null=True, verbose_name=_("نوع موجودیت"))
    entity_id = models.UUIDField(null=True, blank=True, verbose_name=_("شناسه موجودیت"))
    time_range = models.JSONField(default=dict, blank=True, verbose_name=_("محدوده زمانی"))
    method = models.CharField(max_length=20, choices=METHODS, default="5whys", verbose_name=_("روش"))
    analysis_data = models.JSONField(default=dict, blank=True, verbose_name=_("داده تحلیل"))
    root_cause = models.TextField(blank=True, null=True, verbose_name=_("علت ریشه‌ای"))
    findings = models.JSONField(default=list, blank=True, verbose_name=_("یافته‌ها"))
    recommendations = models.JSONField(default=list, blank=True, verbose_name=_("توصیه‌ها"))
    confidence = models.DecimalField(max_digits=5, decimal_places=4, null=True, blank=True, verbose_name=_("میزان اطمینان"))
    status = models.CharField(max_length=20, default="completed", verbose_name=_("وضعیت"))

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("تحلیل علت ریشه‌ای")
        verbose_name_plural = _("تحلیل‌های علت ریشه‌ای")

    def __str__(self):
        return self.title


# ─── Export Center ───────────────────────────────────────────
class ExportJob(TenantMixin):
    FORMATS = [
        ("pdf", "PDF"), ("xlsx", "Excel"), ("csv", "CSV"), ("docx", "Word"),
        ("pptx", "PowerPoint"), ("html", "HTML"), ("md", "Markdown"),
        ("json", "JSON"), ("xml", "XML"), ("yaml", "YAML"),
        ("sql", "SQL"), ("png", "PNG"), ("svg", "SVG"), ("zip", "ZIP"),
    ]
    SOURCE_TYPES = [
        ("dashboard", _("داشبورد")), ("chart", _("نمودار")), ("table", _("جدول")),
        ("dataset", _("دیتاست")), ("report", _("گزارش")), ("analytics", _("تحلیل")),
        ("alarm", _("هشدار")), ("incident", _("رویداد")), ("page", _("صفحه")),
    ]
    user = models.ForeignKey("users.User", on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_("کاربر"))
    source_type = models.CharField(max_length=30, choices=SOURCE_TYPES, verbose_name=_("نوع منبع"))
    source_id = models.UUIDField(null=True, blank=True, verbose_name=_("شناسه منبع"))
    source_name = models.CharField(max_length=200, blank=True, null=True, verbose_name=_("نام منبع"))
    format = models.CharField(max_length=10, choices=FORMATS, verbose_name=_("فرمت"))
    file_size = models.BigIntegerField(null=True, blank=True, verbose_name=_("حجم فایل"))
    file_path = models.CharField(max_length=500, blank=True, null=True, verbose_name=_("مسیر فایل"))
    status = models.CharField(max_length=20, default="pending", choices=[("pending", _("در انتظار")), ("processing", _("در حال پردازش")), ("completed", _("تکمیل")), ("failed", _("خطا"))], verbose_name=_("وضعیت"))
    error_message = models.TextField(blank=True, null=True, verbose_name=_("پیام خطا"))
    options = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات"))

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("کار خروجی")
        verbose_name_plural = _("کارهای خروجی")


class ExportTemplate(TenantMixin):
    name = models.CharField(max_length=200, verbose_name=_("نام"))
    source_type = models.CharField(max_length=30, blank=True, null=True, verbose_name=_("نوع منبع"))
    format = models.CharField(max_length=10, default="pdf", verbose_name=_("فرمت"))
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات"))
    is_system = models.BooleanField(default=False, verbose_name=_("سیستمی"))
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))

    class Meta:
        ordering = ["name"]
        verbose_name = _("قالب خروجی")
        verbose_name_plural = _("قالب‌های خروجی")

    def __str__(self):
        return self.name


# ─── Report Engine ───────────────────────────────────────────
class ReportTemplate(TenantMixin):
    TEMPLATE_TYPES = [
        ("executive", _("مدیریتی")), ("management", _("مدیران")), ("production", _("تولید")),
        ("oee", _("OEE")), ("maintenance", _("تعمیرات")), ("energy", _("انرژی")),
        ("quality", _("کیفیت")), ("alarm", _("هشدار")), ("incident", _("رویداد")),
        ("operator", _("اپراتور")), ("shift", _("شیفت")), ("custom", _("سفارشی")),
    ]
    name = models.CharField(max_length=200, verbose_name=_("نام"))
    template_type = models.CharField(max_length=30, choices=TEMPLATE_TYPES, verbose_name=_("نوع قالب"))
    format = models.CharField(max_length=10, default="pdf", verbose_name=_("فرمت"))
    orientation = models.CharField(max_length=10, default="portrait", choices=[("portrait", _("عمودی")), ("landscape", _("افقی"))], verbose_name=_("جهت"))
    page_size = models.CharField(max_length=10, default="A4", verbose_name=_("اندازه صفحه"))
    sections = models.JSONField(default=list, blank=True, verbose_name=_("بخش‌ها"))
    styling_config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات ظاهری"))
    is_system = models.BooleanField(default=False, verbose_name=_("سیستمی"))
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))

    class Meta:
        ordering = ["name"]
        verbose_name = _("قالب گزارش")
        verbose_name_plural = _("قالب‌های گزارش")

    def __str__(self):
        return self.name


class ReportSchedule(TenantMixin):
    user = models.ForeignKey("users.User", on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_("کاربر"))
    template = models.ForeignKey(ReportTemplate, on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_("قالب"))
    name = models.CharField(max_length=200, verbose_name=_("نام"))
    cron_expression = models.CharField(max_length=100, blank=True, null=True, verbose_name=_("عبارت Cron"))
    format = models.CharField(max_length=10, default="pdf", verbose_name=_("فرمت"))
    delivery_methods = models.JSONField(default=list, blank=True, verbose_name=_("روش‌های ارسال"))
    filters = models.JSONField(default=dict, blank=True, verbose_name=_("فیلترها"))
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))
    last_run_at = models.DateTimeField(null=True, blank=True, verbose_name=_("آخرین اجرا"))
    next_run_at = models.DateTimeField(null=True, blank=True, verbose_name=_("اجرای بعدی"))

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("زمان‌بندی گزارش")
        verbose_name_plural = _("زمان‌بندی گزارش‌ها")

    def __str__(self):
        return self.name


# ─── Share Center ────────────────────────────────────────────
class ShareLink(TenantMixin):
    PERMISSIONS = [("read", _("فقط خواندنی")), ("edit", _("قابل ویرایش"))]
    user = models.ForeignKey("users.User", on_delete=models.CASCADE, verbose_name=_("کاربر"))
    source_type = models.CharField(max_length=30, verbose_name=_("نوع منبع"))
    source_id = models.UUIDField(verbose_name=_("شناسه منبع"))
    token = models.CharField(max_length=64, unique=True, verbose_name=_("توکن"))
    password_hash = models.CharField(max_length=256, blank=True, null=True, verbose_name=_("رمز عبور (هش)"))
    expires_at = models.DateTimeField(null=True, blank=True, verbose_name=_("انقضا"))
    max_views = models.IntegerField(null=True, blank=True, verbose_name=_("حداکثر بازدید"))
    current_views = models.IntegerField(default=0, verbose_name=_("بازدید فعلی"))
    permissions = models.CharField(max_length=20, choices=PERMISSIONS, default="read", verbose_name=_("مجوزها"))
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("لینک اشتراک")
        verbose_name_plural = _("لینک‌های اشتراک")

    def __str__(self):
        return f"{self.source_type}/{self.source_id}"
"""


def gen_serializers_all():
    return r"""# Phase 5 — Serializers
from rest_framework import serializers
from .models import (
    Provider, Analysis, ChatSession, ChatMessage,
    PredictionModel, PredictionResult, RCAAnalysis,
    ExportJob, ExportTemplate, ReportTemplate, ReportSchedule, ShareLink
)


class ProviderSerializer(serializers.ModelSerializer):
    provider_type_display = serializers.SerializerMethodField()

    class Meta:
        model = Provider
        exclude = ["api_key_encrypted"]
        read_only_fields = ["last_health_check", "last_health_check_ok"]

    def get_provider_type_display(self, obj):
        return obj.get_provider_type_display()


class ProviderWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Provider
        fields = "__all__"


class AnalysisSerializer(serializers.ModelSerializer):
    operation_display = serializers.SerializerMethodField()
    analysis_type_display = serializers.SerializerMethodField()

    class Meta:
        model = Analysis
        fields = "__all__"
        read_only_fields = ["execution_time_ms"]

    def get_operation_display(self, obj):
        return obj.get_operation_display()

    def get_analysis_type_display(self, obj):
        return obj.get_analysis_type_display()


class ChatSessionSerializer(serializers.ModelSerializer):
    message_count = serializers.SerializerMethodField()

    class Meta:
        model = ChatSession
        fields = "__all__"
        read_only_fields = ["total_messages", "total_tokens", "total_cost"]

    def get_message_count(self, obj):
        return obj.messages.count()


class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = "__all__"
        read_only_fields = ["tokens_input", "tokens_output", "cost", "latency_ms"]


class PredictionModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = PredictionModel
        fields = "__all__"


class PredictionResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = PredictionResult
        fields = "__all__"


class RCAAnalysisSerializer(serializers.ModelSerializer):
    method_display = serializers.SerializerMethodField()

    class Meta:
        model = RCAAnalysis
        fields = "__all__"

    def get_method_display(self, obj):
        return obj.get_method_display()


class ExportJobSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExportJob
        fields = "__all__"
        read_only_fields = ["file_size", "file_path", "status", "error_message"]


class ExportTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExportTemplate
        fields = "__all__"


class ReportTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportTemplate
        fields = "__all__"


class ReportScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportSchedule
        fields = "__all__"


class ShareLinkSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShareLink
        fields = "__all__"
        read_only_fields = ["token", "current_views"]
"""


def gen_views_all():
    return r"""# Phase 5 — Views
import uuid
from rest_framework import viewsets, status, mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import (
    Provider, Analysis, ChatSession, ChatMessage,
    PredictionModel, PredictionResult, RCAAnalysis,
    ExportJob, ExportTemplate, ReportTemplate, ReportSchedule, ShareLink
)
from .serializers import (
    ProviderSerializer, ProviderWriteSerializer,
    AnalysisSerializer, ChatSessionSerializer, ChatMessageSerializer,
    PredictionModelSerializer, PredictionResultSerializer, RCAAnalysisSerializer,
    ExportJobSerializer, ExportTemplateSerializer,
    ReportTemplateSerializer, ReportScheduleSerializer, ShareLinkSerializer
)


# ─── Provider ───────────────────────────────────────────────
class ProviderViewSet(viewsets.ModelViewSet):
    queryset = Provider.objects.all()
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return ProviderWriteSerializer
        return ProviderSerializer

    @action(detail=False, methods=["post"])
    def test(self, request):
        serializer = ProviderWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # TODO: actual test connection
        return Response({"status": "ok", "message": "اتصال با موفقیت برقرار شد"})

    @action(detail=False, methods=["post"])
    def health_check(self, request):
        results = []
        for provider in Provider.objects.filter(is_active=True):
            # TODO: actual health check
            results.append({"id": str(provider.id), "name": provider.name, "status": "ok"})
        return Response({"results": results})


# ─── Analytics ──────────────────────────────────────────────
class AnalysisViewSet(viewsets.ModelViewSet):
    queryset = Analysis.objects.all()
    serializer_class = AnalysisSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=["post"])
    def run(self, request):
        'Run a new analysis'
        data = request.data.copy()
        data["user"] = request.user.id if request.user.is_authenticated else None
        # TODO: Execute actual analysis
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=["post"])
    def compare(self, request):
        'Compare two analyses'
        ids = request.data.get("ids", [])
        analyses = Analysis.objects.filter(id__in=ids)
        serializer = self.get_serializer(analyses, many=True)
        return Response(serializer.data)


# ─── Copilot ────────────────────────────────────────────────
class ChatSessionViewSet(viewsets.ModelViewSet):
    queryset = ChatSession.objects.all()
    serializer_class = ChatSessionSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=["post"])
    def send_message(self, request, pk=None):
        session = self.get_object()
        content = request.data.get("content", "")
        provider = request.data.get("provider", None)
        # Create user message
        user_msg = ChatMessage.objects.create(
            session=session, role="user", content=content
        )
        # TODO: Actual AI response
        ai_msg = ChatMessage.objects.create(
            session=session, role="assistant",
            content=f"پاسخ به: {content}",
            provider_used=provider or "system",
        )
        session.total_messages = session.messages.count()
        session.save()
        return Response(ChatMessageSerializer(ai_msg).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def generate_title(self, request, pk=None):
        session = self.get_object()
        # TODO: AI-generated title from first message
        if not session.title:
            session.title = f"Chat {session.created_at.strftime('%Y-%m-%d %H:%M')}"
            session.save()
        return Response({"title": session.title})


class ChatMessageViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ChatMessage.objects.all()
    serializer_class = ChatMessageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        session_id = self.request.query_params.get("session")
        if session_id:
            qs = qs.filter(session_id=session_id)
        return qs


# ─── Predictions ────────────────────────────────────────────
class PredictionModelViewSet(viewsets.ModelViewSet):
    queryset = PredictionModel.objects.all()
    serializer_class = PredictionModelSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=["post"])
    def train(self, request, pk=None):
        model = self.get_object()
        # TODO: Actual training
        model.last_trained_at = timezone.now()
        model.save()
        return Response({"status": "training_started"})

    @action(detail=True, methods=["post"])
    def predict(self, request, pk=None):
        model = self.get_object()
        # TODO: Actual prediction
        return Response({"status": "ok", "prediction": None})


class PredictionResultViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = PredictionResult.objects.all()
    serializer_class = PredictionResultSerializer
    permission_classes = [IsAuthenticated]


# ─── RCA ────────────────────────────────────────────────────
class RCAAnalysisViewSet(viewsets.ModelViewSet):
    queryset = RCAAnalysis.objects.all()
    serializer_class = RCAAnalysisSerializer
    permission_classes = [IsAuthenticated]


# ─── Export ─────────────────────────────────────────────────
class ExportJobViewSet(viewsets.ModelViewSet):
    queryset = ExportJob.objects.all()
    serializer_class = ExportJobSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=["get"])
    def download(self, request, pk=None):
        job = self.get_object()
        # TODO: Serve file
        return Response({"url": job.file_path})


class ExportTemplateViewSet(viewsets.ModelViewSet):
    queryset = ExportTemplate.objects.all()
    serializer_class = ExportTemplateSerializer
    permission_classes = [IsAuthenticated]


# ─── Reports ────────────────────────────────────────────────
class ReportTemplateViewSet(viewsets.ModelViewSet):
    queryset = ReportTemplate.objects.all()
    serializer_class = ReportTemplateSerializer
    permission_classes = [IsAuthenticated]


class ReportScheduleViewSet(viewsets.ModelViewSet):
    queryset = ReportSchedule.objects.all()
    serializer_class = ReportScheduleSerializer
    permission_classes = [IsAuthenticated]


# ─── Share ──────────────────────────────────────────────────
class ShareLinkViewSet(mixins.CreateModelMixin,
                       mixins.RetrieveModelMixin,
                       mixins.DestroyModelMixin,
                       mixins.ListModelMixin,
                       viewsets.GenericViewSet):
    queryset = ShareLink.objects.all()
    serializer_class = ShareLinkSerializer
    permission_classes = [IsAuthenticated]
"""


def gen_urls():
    """Generate shared urls.py importing all app urls"""
    lines = ['"""Phase 5 URL routing"""',
             'from django.urls import path, include',
             '',
             'urlpatterns = ['
             ]
    endpoints = ["providers", "analyses", "chat-sessions", "chat-messages",
                 "prediction-models", "prediction-results", "rca-analyses",
                 "export-jobs", "export-templates", "report-templates",
                 "report-schedules", "share-links"]
    for ep in endpoints:
        app = ep.replace("-", "_")
        if ep == "chat-sessions":
            app = "ai_copilot"
        elif ep == "chat-messages":
            app = "ai_copilot"
        elif ep == "prediction-models":
            app = "ai_predictions"
        elif ep == "prediction-results":
            app = "ai_predictions"
        elif ep == "rca-analyses":
            app = "ai_rca"
        elif ep == "export-jobs" or ep == "export-templates":
            app = "export_center"
        elif ep == "report-templates" or ep == "report-schedules":
            app = "report_engine"
        elif ep == "share-links":
            app = "share_center"
        elif ep == "analyses":
            app = "ai_analytics"
        elif ep == "providers":
            app = "ai_providers"
        lines.append(f"    path('api/ai/', include('apps.{app}.urls')),")
    lines.append("]")
    return "\n".join(lines)


def generate_backend():
    """Generate all backend files for Phase 5"""
    apps_dir = APPS

    app_names = [a["name"] for a in APPS_CONFIG]

    # Write models.py (shared)
    for app_name in app_names:
        app_dir = os.path.join(apps_dir, app_name)
        os.makedirs(app_dir, exist_ok=True)

        # __init__.py
        with open(os.path.join(app_dir, "__init__.py"), "w", encoding="utf-8") as f:
            f.write(f"# {app_name}\n")

        # apps.py
        config = [a for a in APPS_CONFIG if a["name"] == app_name][0]
        with open(os.path.join(app_dir, "apps.py"), "w", encoding="utf-8") as f:
            f.write(gen_apps(app_name, config["verbose"]))

    # Write shared models.py (in ai_providers)
    with open(os.path.join(apps_dir, "ai_providers", "models.py"), "w", encoding="utf-8") as f:
        f.write(gen_models_all())
    # Copy models.py to other apps as imports
    for app_name in app_names[1:]:
        with open(os.path.join(apps_dir, app_name, "models.py"), "w", encoding="utf-8") as f:
            f.write(f"from apps.ai_providers.models import *\n")

    # Write serializers (in ai_providers)
    with open(os.path.join(apps_dir, "ai_providers", "serializers.py"), "w", encoding="utf-8") as f:
        f.write(gen_serializers_all())
    for app_name in app_names[1:]:
        with open(os.path.join(apps_dir, app_name, "serializers.py"), "w", encoding="utf-8") as f:
            f.write(f"from apps.ai_providers.serializers import *\n")

    # Write views (in ai_providers)
    with open(os.path.join(apps_dir, "ai_providers", "views.py"), "w", encoding="utf-8") as f:
        f.write(gen_views_all())
    for app_name in app_names[1:]:
        with open(os.path.join(apps_dir, app_name, "views.py"), "w", encoding="utf-8") as f:
            f.write(f"from apps.ai_providers.views import *\n")

    # Write admin.py
    admin_content = """from django.contrib import admin
from apps.ai_providers.models import *

@admin.register(Provider)
class ProviderAdmin(admin.ModelAdmin):
    list_display = ["name", "provider_type", "status", "priority", "is_active"]
    list_filter = ["provider_type", "status", "is_active"]
    search_fields = ["name"]

@admin.register(Analysis)
class AnalysisAdmin(admin.ModelAdmin):
    list_display = ["operation", "analysis_type", "status", "created_at"]
    list_filter = ["analysis_type", "operation", "status"]

@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ["title", "user", "total_messages", "created_at"]

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ["role", "session", "created_at"]
    list_filter = ["role"]

@admin.register(PredictionModel)
class PredictionModelAdmin(admin.ModelAdmin):
    list_display = ["name", "model_type", "algorithm", "accuracy", "is_active"]

@admin.register(PredictionResult)
class PredictionResultAdmin(admin.ModelAdmin):
    list_display = ["model", "prediction_date", "predicted_value", "actual_value"]

@admin.register(RCAAnalysis)
class RCAAnalysisAdmin(admin.ModelAdmin):
    list_display = ["title", "method", "status", "created_at"]

@admin.register(ExportJob)
class ExportJobAdmin(admin.ModelAdmin):
    list_display = ["source_type", "format", "status", "created_at"]
    list_filter = ["format", "status"]

@admin.register(ExportTemplate)
class ExportTemplateAdmin(admin.ModelAdmin):
    list_display = ["name", "format", "is_active"]

@admin.register(ReportTemplate)
class ReportTemplateAdmin(admin.ModelAdmin):
    list_display = ["name", "template_type", "format", "orientation"]

@admin.register(ReportSchedule)
class ReportScheduleAdmin(admin.ModelAdmin):
    list_display = ["name", "template", "is_active", "next_run_at"]

@admin.register(ShareLink)
class ShareLinkAdmin(admin.ModelAdmin):
    list_display = ["source_type", "source_id", "permissions", "expires_at", "is_active"]
"""
    for app_name in app_names:
        with open(os.path.join(apps_dir, app_name, "admin.py"), "w", encoding="utf-8") as f:
            f.write(admin_content)

    # Write urls.py for each app
    url_templates = {
        "ai_providers": ['providers', 'analyses'],
        "ai_analytics": ['analyses'],
        "ai_copilot": ['chat-sessions', 'chat-messages'],
        "ai_predictions": ['prediction-models', 'prediction-results'],
        "ai_rca": ['rca-analyses'],
        "export_center": ['export-jobs', 'export-templates'],
        "report_engine": ['report-templates', 'report-schedules'],
        "share_center": ['share-links'],
    }
    for app_name, eps in url_templates.items():
        router_regs = []
        for ep in eps:
            name_parts = ep.replace("-", "_").split("_")
            viewset_name = "".join(p.title() for p in name_parts) + "ViewSet"
            router_regs.append(f'router.register(r"{ep}", views.{viewset_name})')
        urls_content = f'''from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
''' + "\n".join(router_regs) + '''
urlpatterns = router.urls
'''
        with open(os.path.join(apps_dir, app_name, "urls.py"), "w", encoding="utf-8") as f:
            f.write(urls_content)

    # Write tests.py
    for app_name in app_names:
        with open(os.path.join(apps_dir, app_name, "tests.py"), "w", encoding="utf-8") as f:
            f.write(f"# Tests for {app_name}\n")

    # Update settings
    settings_path = os.path.join(BASE, "config", "settings", "base.py")
    with open(settings_path, "r", encoding="utf-8") as f:
        content = f.read()

    marker = "    # Phase 4 — Manufacturing Execution Core (MES)"
    phase5_apps = [
        "    'apps.ai_providers',",
        "    'apps.ai_analytics',",
        "    'apps.ai_copilot',",
        "    'apps.ai_predictions',",
        "    'apps.ai_rca',",
        "    'apps.export_center',",
        "    'apps.report_engine',",
        "    'apps.share_center',",
    ]
    phase5_section = "\n".join([
        "    # Phase 5 — AI Analytics Engine",
    ] + phase5_apps)

    if marker in content:
        content = content.replace(marker, marker + "\n" + phase5_section)
        with open(settings_path, "w", encoding="utf-8") as f:
            f.write(content)
        print("[OK] Settings updated")
    else:
        print("[WARN] Phase 4 marker not found in settings")

    # Update urls.py
    urls_path = os.path.join(BASE, "config", "urls.py")
    with open(urls_path, "r", encoding="utf-8") as f:
        content = f.read()

    marker2 = "    # Phase 4 — Manufacturing Execution Core (MES)"
    phase5_urls = [
        "    path('api/ai/', include('apps.ai_providers.urls')),",
        "    path('api/ai/', include('apps.ai_analytics.urls')),",
        "    path('api/ai/', include('apps.ai_copilot.urls')),",
        "    path('api/ai/', include('apps.ai_predictions.urls')),",
        "    path('api/ai/', include('apps.ai_rca.urls')),",
        "    path('api/ai/', include('apps.export_center.urls')),",
        "    path('api/ai/', include('apps.report_engine.urls')),",
        "    path('api/ai/', include('apps.share_center.urls')),",
    ]
    phase5_url_section = "\n".join([
        "    # Phase 5 — AI Analytics Engine",
    ] + phase5_urls)

    if marker2 in content:
        content = content.replace(marker2, marker2 + "\n" + phase5_url_section)
        with open(urls_path, "w", encoding="utf-8") as f:
            f.write(content)
        print("[OK] URLs updated")

    # Validate
    import subprocess
    for app_name in app_names:
        for fn in ["models.py", "serializers.py", "views.py", "urls.py"]:
            fp = os.path.join(apps_dir, app_name, fn)
            result = subprocess.run(
                [sys.executable, "-m", "py_compile", fp],
                capture_output=True, text=True
            )
            if result.returncode == 0:
                print(f"  [OK] {app_name}/{fn}")
            else:
                print(f"  [ERR] {app_name}/{fn}: {result.stderr.strip()}")

    # API Client update
    api_ts_path = os.path.join(F, "..", "lib", "api.ts")
    api_additions = """
// ═══════════════════════════════════════════════════════════════════════
// Phase 5 — AI Analytics Engine
// ═══════════════════════════════════════════════════════════════════════

// ─── AI Providers ─────────────────────────────────────────
export const providerAPI = {
  list: (p?: any) => api.get("/ai/providers/", { params: p }),
  create: (d: any) => api.post("/ai/providers/", d),
  get: (id: string) => api.get(\`/ai/providers/\${id}/\`),
  update: (id: string, d: any) => api.patch(\`/ai/providers/\${id}/\`, d),
  delete: (id: string) => api.delete(\`/ai/providers/\${id}/\`),
  test: (d: any) => api.post("/ai/providers/test/", d),
  healthCheck: () => api.post("/ai/providers/health-check/"),
};

// ─── AI Analytics ─────────────────────────────────────────
export const analysisAPI = {
  list: (p?: any) => api.get("/ai/analyses/", { params: p }),
  create: (d: any) => api.post("/ai/analyses/", d),
  get: (id: string) => api.get(\`/ai/analyses/\${id}/\`),
  run: (d: any) => api.post("/ai/analyses/run/", d),
  compare: (ids: string[]) => api.post("/ai/analyses/compare/", { ids }),
};

// ─── AI Copilot ───────────────────────────────────────────
export const chatSessionAPI = {
  list: (p?: any) => api.get("/ai/chat-sessions/", { params: p }),
  create: (d: any) => api.post("/ai/chat-sessions/", d),
  get: (id: string) => api.get(\`/ai/chat-sessions/\${id}/\`),
  update: (id: string, d: any) => api.patch(\`/ai/chat-sessions/\${id}/\`, d),
  delete: (id: string) => api.delete(\`/ai/chat-sessions/\${id}/\`),
  sendMessage: (id: string, d: any) => api.post(\`/ai/chat-sessions/\${id}/send_message/\`, d),
  generateTitle: (id: string) => api.post(\`/ai/chat-sessions/\${id}/generate_title/\`),
};
export const chatMessageAPI = {
  list: (p?: any) => api.get("/ai/chat-messages/", { params: p }),
  get: (id: string) => api.get(\`/ai/chat-messages/\${id}/\`),
};

// ─── AI Predictions ───────────────────────────────────────
export const predictionModelAPI = {
  list: (p?: any) => api.get("/ai/prediction-models/", { params: p }),
  create: (d: any) => api.post("/ai/prediction-models/", d),
  get: (id: string) => api.get(\`/ai/prediction-models/\${id}/\`),
  update: (id: string, d: any) => api.patch(\`/ai/prediction-models/\${id}/\`, d),
  delete: (id: string) => api.delete(\`/ai/prediction-models/\${id}/\`),
  train: (id: string) => api.post(\`/ai/prediction-models/\${id}/train/\`),
  predict: (id: string, d?: any) => api.post(\`/ai/prediction-models/\${id}/predict/\`, d),
};
export const predictionResultAPI = {
  list: (p?: any) => api.get("/ai/prediction-results/", { params: p }),
  get: (id: string) => api.get(\`/ai/prediction-results/\${id}/\`),
};

// ─── RCA ──────────────────────────────────────────────────
export const rcaAPI = {
  list: (p?: any) => api.get("/ai/rca-analyses/", { params: p }),
  create: (d: any) => api.post("/ai/rca-analyses/", d),
  get: (id: string) => api.get(\`/ai/rca-analyses/\${id}/\`),
};

// ─── Export Center ────────────────────────────────────────
export const exportJobAPI = {
  list: (p?: any) => api.get("/ai/export-jobs/", { params: p }),
  create: (d: any) => api.post("/ai/export-jobs/", d),
  get: (id: string) => api.get(\`/ai/export-jobs/\${id}/\`),
  download: (id: string) => api.get(\`/ai/export-jobs/\${id}/download/\`),
};
export const exportTemplateAPI = {
  list: (p?: any) => api.get("/ai/export-templates/", { params: p }),
  create: (d: any) => api.post("/ai/export-templates/", d),
  get: (id: string) => api.get(\`/ai/export-templates/\${id}/\`),
  update: (id: string, d: any) => api.patch(\`/ai/export-templates/\${id}/\`, d),
  delete: (id: string) => api.delete(\`/ai/export-templates/\${id}/\`),
};

// ─── Report Engine ────────────────────────────────────────
export const reportTemplateAPI = {
  list: (p?: any) => api.get("/ai/report-templates/", { params: p }),
  create: (d: any) => api.post("/ai/report-templates/", d),
  get: (id: string) => api.get(\`/ai/report-templates/\${id}/\`),
  update: (id: string, d: any) => api.patch(\`/ai/report-templates/\${id}/\`, d),
  delete: (id: string) => api.delete(\`/ai/report-templates/\${id}/\`),
};
export const reportScheduleAPI = {
  list: (p?: any) => api.get("/ai/report-schedules/", { params: p }),
  create: (d: any) => api.post("/ai/report-schedules/", d),
  get: (id: string) => api.get(\`/ai/report-schedules/\${id}/\`),
  update: (id: string, d: any) => api.patch(\`/ai/report-schedules/\${id}/\`, d),
  delete: (id: string) => api.delete(\`/ai/report-schedules/\${id}/\`),
};

// ─── Share Center ─────────────────────────────────────────
export const shareLinkAPI = {
  list: (p?: any) => api.get("/ai/share-links/", { params: p }),
  create: (d: any) => api.post("/ai/share-links/", d),
  get: (id: string) => api.get(\`/ai/share-links/\${id}/\`),
  delete: (id: string) => api.delete(\`/ai/share-links/\${id}/\`),
};
"""
    with open(api_ts_path, "a", encoding="utf-8") as f:
        f.write(api_additions)
    print("[OK] API client updated")

    print("\n[OK] Phase 5 backend generated!")
    print("    - 8 Django apps")
    print("    - 12 models")
    print("    - Settings + URLs updated")
    print("    - API client updated")


if __name__ == "__main__":
    generate_backend()
