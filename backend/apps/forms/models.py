
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel
import uuid


class FormStatus(models.TextChoices):
    DRAFT = "draft", _("پیش‌نویس")
    PUBLISHED = "published", _("منتشر شده")
    ARCHIVED = "archived", _("بایگانی شده")


class FormFieldType(models.TextChoices):
    TEXT = "text", _("متن")
    TEXTAREA = "textarea", _("متن بلند")
    NUMBER = "number", _("عدد")
    DATE = "date", _("تاریخ")
    DATETIME = "datetime", _("تاریخ و زمان")
    TIME = "time", _("زمان")
    SELECT = "select", _("انتخاب تکی")
    MULTI_SELECT = "multi_select", _("انتخاب چندتایی")
    CHECKBOX = "checkbox", _("چک‌باکس")
    RADIO = "radio", _("رادیو")
    FILE = "file", _("فایل")
    IMAGE = "image", _("تصویر")
    SIGNATURE = "signature", _("امضا")
    BARCODE = "barcode", _("بارکد")
    QRCODE = "qrcode", _("کیوآر کد")
    GPS = "gps", _("موقعیت جغرافیایی")
    TABLE = "table", _("جدول")
    CALCULATED = "calculated", _("محاسباتی")
    SECTION = "section", _("بخش")
    REPEATER = "repeater", _("تکرارشونده")
    HIDDEN = "hidden", _("مخفی")
    STATIC = "static", _("متن ثابت")
    EMAIL = "email", _("ایمیل")
    PHONE = "phone", _("تلفن")
    COLOR = "color", _("رنگ")
    RATING = "rating", _("امتیاز")
    SLIDER = "slider", _("اسلایدر")
    SWITCH = "switch", _("سوییچ")
    TAGS = "tags", _("برچسب‌ها")


class Form(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    code = models.CharField(max_length=100, unique=True, verbose_name=_("کد"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    category = models.CharField(max_length=100, blank=True, default="", verbose_name=_("دسته‌بندی"))
    icon = models.CharField(max_length=50, blank=True, default="", verbose_name=_("آیکون"))
    color = models.CharField(max_length=7, blank=True, default="#2563eb", verbose_name=_("رنگ"))
    version = models.IntegerField(default=1, verbose_name=_("نسخه"))
    status = models.CharField(max_length=20, choices=FormStatus.choices, default=FormStatus.DRAFT, verbose_name=_("وضعیت"))
    layout = models.JSONField(default=dict, blank=True, verbose_name=_("چیدمان"))
    theme = models.JSONField(default=dict, blank=True, verbose_name=_("تم"))
    is_template = models.BooleanField(default=False, verbose_name=_("قالب"))
    allow_offline = models.BooleanField(default=False, verbose_name=_("آفلاین"))
    require_approval = models.BooleanField(default=False, verbose_name=_("نیاز به تأیید"))
    data_retention_days = models.IntegerField(default=365, verbose_name=_("مدت نگهداری داده"))
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات"))
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="forms_created", verbose_name=_("ایجاد کننده"))
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("فرم")
        verbose_name_plural = _("فرم‌ها")
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.name} v{self.version}"


class FormField(TenantAwareModel):
    form = models.ForeignKey(Form, on_delete=models.CASCADE, related_name="fields", verbose_name=_("فرم"))
    name = models.CharField(max_length=255, verbose_name=_("نام فیلد"))
    label = models.CharField(max_length=255, verbose_name=_("برچسب"))
    field_type = models.CharField(max_length=30, choices=FormFieldType.choices, default=FormFieldType.TEXT, verbose_name=_("نوع فیلد"))
    required = models.BooleanField(default=False, verbose_name=_("اجباری"))
    unique = models.BooleanField(default=False, verbose_name=_("یکتا"))
    min_length = models.IntegerField(null=True, blank=True, verbose_name=_("حداقل طول"))
    max_length = models.IntegerField(null=True, blank=True, verbose_name=_("حداکثر طول"))
    min_value = models.DecimalField(max_digits=20, decimal_places=5, null=True, blank=True, verbose_name=_("حداقل مقدار"))
    max_value = models.DecimalField(max_digits=20, decimal_places=5, null=True, blank=True, verbose_name=_("حداکثر مقدار"))
    regex_pattern = models.CharField(max_length=500, blank=True, default="", verbose_name=_("الگوی Regex"))
    custom_validation = models.TextField(blank=True, default="", verbose_name=_("اعتبارسنجی سفارشی"))
    options = models.JSONField(default=list, blank=True, verbose_name=_("گزینه‌ها"))
    options_dynamic = models.JSONField(default=dict, blank=True, verbose_name=_("گزینه‌های داینامیک"))
    sort_order = models.IntegerField(default=0, verbose_name=_("ترتیب"))
    column_span = models.IntegerField(default=1, verbose_name=_("عرض ستون"))
    section = models.CharField(max_length=255, blank=True, default="", verbose_name=_("بخش"))
    default_value = models.TextField(blank=True, default="", verbose_name=_("مقدار پیش‌فرض"))
    placeholder = models.CharField(max_length=500, blank=True, default="", verbose_name=_("محل نگارش"))
    help_text = models.TextField(blank=True, default="", verbose_name=_("متن راهنما"))
    visibility_rule = models.TextField(blank=True, default="", verbose_name=_("قانون نمایش"))
    readonly_rule = models.TextField(blank=True, default="", verbose_name=_("قانون فقط خواندنی"))
    calculated_formula = models.TextField(blank=True, default="", verbose_name=_("فرمول محاسبه"))
    data_type = models.CharField(max_length=30, blank=True, default="string", verbose_name=_("نوع داده برای تحلیل"))
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات پیشرفته"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("فیلد فرم")
        verbose_name_plural = _("فیلدهای فرم")
        ordering = ["sort_order"]

    def __str__(self):
        return f"{self.form.name} / {self.label}"


class FormSubmission(TenantAwareModel):
    form = models.ForeignKey(Form, on_delete=models.CASCADE, related_name="submissions", verbose_name=_("فرم"))
    data = models.JSONField(verbose_name=_("داده"))
    status = models.CharField(max_length=20, default="submitted", verbose_name=_("وضعیت"))
    submitted_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="form_submissions", verbose_name=_("ثبت کننده"))
    submitted_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ ثبت"))
    geo_location = models.JSONField(default=dict, blank=True, verbose_name=_("موقعیت"))
    device_info = models.JSONField(default=dict, blank=True, verbose_name=_("اطلاعات دستگاه"))
    approved_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="form_approvals", verbose_name=_("تأیید کننده"))
    approved_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ تأیید"))
    rejection_reason = models.TextField(blank=True, default="", verbose_name=_("دلیل رد"))
    version = models.IntegerField(default=1, verbose_name=_("نسخه"))
    parent = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True, related_name="revisions", verbose_name=_("نسخه والد"))
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("داده فرم")
        verbose_name_plural = _("داده‌های فرم")
        ordering = ["-submitted_at"]

    def __str__(self):
        return f"{self.form.name} #{self.id}"
