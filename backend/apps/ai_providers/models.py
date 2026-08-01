# Phase 5 — AI Analytics Engine Models
import uuid
from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class TimestampMixin(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class TenantMixin(TimestampMixin):
    tenant = models.ForeignKey(
        "tenants.Tenant",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="%(app_label)s_%(class)s_set",
    )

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
    supported_models = models.JSONField(default=list, blank=True, verbose_name=_("مدل‌ها"))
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
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_("کاربر"))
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
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ai_chat_sessions", verbose_name=_("کاربر"))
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
    created_at = models.DateTimeField(auto_now_add=True)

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
    prediction_date = models.DateField(verbose_name=_("تاریخ پیش‌بینی"))
    predicted_value = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True, verbose_name=_("مقدار پیش‌بینی"))
    actual_value = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True, verbose_name=_("مقدار واقعی"))
    lower_bound = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True, verbose_name=_("کران پایین"))
    upper_bound = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True, verbose_name=_("کران بالا"))
    confidence = models.DecimalField(max_digits=5, decimal_places=4, null=True, blank=True, verbose_name=_("میزان اطمینان"))
    features_used = models.JSONField(default=dict, blank=True, verbose_name=_("ویژگی‌های استفاده شده"))
    is_validated = models.BooleanField(default=False, verbose_name=_("تأیید شده"))
    validated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_("تأییدکننده"))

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
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_("کاربر"))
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
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_("کاربر"))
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
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_("کاربر"))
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
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name=_("کاربر"))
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
