
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class ProductCategory(TenantAwareModel):
    name = models.CharField(max_length=255); code = models.SlugField(max_length=100)
    parent = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True)
    class Meta: verbose_name = _("دسته محصول"); verbose_name_plural = _("دسته‌بندی محصولات")
    def __str__(self): return self.name


class Product(TenantAwareModel):
    PROD_TYPES = [("raw", _("مواد اولیه")), ("semi", _("نیمه ساخته")), ("finished", _("نهایی")), ("packaging", _("بسته‌بندی")), ("consumable", _("مصرفی")), ("waste", _("ضایعات"))]
    category = models.ForeignKey(ProductCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name="products")
    name = models.CharField(max_length=255, verbose_name=_("نام محصول"))
    code = models.SlugField(max_length=100, verbose_name=_("کد محصول"))
    product_type = models.CharField(max_length=20, choices=PROD_TYPES, default="finished", verbose_name=_("نوع"))
    unit = models.CharField(max_length=50, default="عدد", verbose_name=_("واحد اندازه‌گیری"))
    is_active = models.BooleanField(default=True)
    class Meta: verbose_name = _("محصول"); verbose_name_plural = _("محصولات"); unique_together = [["tenant", "code"]]
    def __str__(self): return f"{self.code} - {self.name}"


class Recipe(TenantAwareModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="recipes")
    name = models.CharField(max_length=255); code = models.SlugField(max_length=100)
    version = models.IntegerField(default=1); is_active = models.BooleanField(default=True)
    instructions = models.TextField(blank=True, default="")
    class Meta: verbose_name = _("دستورالعمل"); verbose_name_plural = _("دستورالعمل‌ها")
    def __str__(self): return f"{self.product.name} - {self.name} v{self.version}"


class RecipeMaterial(TenantAwareModel):
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name="materials")
    material = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.FloatField(verbose_name=_("مقدار")); unit = models.CharField(max_length=50)
    wastage_percent = models.FloatField(default=0)
    class Meta: verbose_name = _("ماده اولیه دستورالعمل"); verbose_name_plural = _("مواد اولیه دستورالعمل")


class BOM(TenantAwareModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="boms")
    name = models.CharField(max_length=255); code = models.SlugField(max_length=100)
    version = models.IntegerField(default=1); is_active = models.BooleanField(default=True)
    class Meta: verbose_name = "BOM"; verbose_name_plural = "BOM‌ها"
    def __str__(self): return f"{self.product.name} - {self.name} v{self.version}"


class BOMMaterial(TenantAwareModel):
    bom = models.ForeignKey(BOM, on_delete=models.CASCADE, related_name="materials")
    material = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.FloatField(verbose_name=_("مقدار")); unit = models.CharField(max_length=50)
    scrap_percent = models.FloatField(default=0)


class Material(TenantAwareModel):
    TYPES = [("raw", _("مواد اولیه")), ("consumable", _("مواد مصرفی")), ("auxiliary", _("مواد کمکی")),
             ("packaging", _("بسته‌بندی")), ("semi", _("نیمه ساخته"))]
    name = models.CharField(max_length=255); code = models.SlugField(max_length=100)
    material_type = models.CharField(max_length=20, choices=TYPES)
    unit = models.CharField(max_length=50); min_stock = models.FloatField(default=0)
    max_stock = models.FloatField(default=0); supplier = models.CharField(max_length=255, blank=True, default="")
    is_active = models.BooleanField(default=True)
    class Meta: verbose_name = _("ماده"); verbose_name_plural = _("مواد"); unique_together = [["tenant", "code"]]
    def __str__(self): return f"{self.code} - {self.name}"


class MaterialBatch(TenantAwareModel):
    material = models.ForeignKey(Material, on_delete=models.CASCADE, related_name="batches")
    batch_no = models.CharField(max_length=100); quantity = models.FloatField()
    unit = models.CharField(max_length=50); production_date = models.DateField(null=True, blank=True)
    expiry_date = models.DateField(null=True, blank=True); status = models.CharField(max_length=20, default="available")
    class Meta: verbose_name = _("بچ"); verbose_name_plural = _("بچ‌ها")
    def __str__(self): return f"{self.material.code} - {self.batch_no}"


class WorkOrder(TenantAwareModel):
    STATUS = [("draft", _("پیش‌نویس")), ("scheduled", _("برنامه‌ریزی")), ("in_progress", _("در حال تولید")),
              ("completed", _("تکمیل")), ("hold", _("متوقف")), ("cancelled", _("لغو"))]
    PRIORITY = [("low", _("کم")), ("medium", _("متوسط")), ("high", _("زیاد")), ("urgent", _("فوری"))]

    code = models.CharField(max_length=100, verbose_name=_("کد سفارش"))
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="work_orders", verbose_name=_("محصول"))
    quantity = models.FloatField(verbose_name=_("تعداد"))
    priority = models.CharField(max_length=20, choices=PRIORITY, default="medium", verbose_name=_("اولویت"))
    production_line = models.ForeignKey("production.ProductionLine", on_delete=models.SET_NULL, null=True, related_name="work_orders")
    machine = models.ForeignKey("production.Machine", on_delete=models.SET_NULL, null=True, blank=True)
    operator = models.ForeignKey("personnel.Employee", on_delete=models.SET_NULL, null=True, blank=True, related_name="work_orders")
    shift_date = models.ForeignKey("shift.ShiftDate", on_delete=models.SET_NULL, null=True, blank=True)
    recipe = models.ForeignKey(Recipe, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS, default="draft")
    scheduled_start = models.DateTimeField(null=True, blank=True)
    scheduled_end = models.DateTimeField(null=True, blank=True)
    actual_start = models.DateTimeField(null=True, blank=True)
    actual_end = models.DateTimeField(null=True, blank=True)
    quantity_produced = models.FloatField(default=0)
    quantity_rejected = models.FloatField(default=0)
    notes = models.TextField(blank=True, default="")
    created_by = models.ForeignKey("personnel.Employee", on_delete=models.SET_NULL, null=True, blank=True, related_name="created_work_orders")
    class Meta: verbose_name = _("سفارش تولید"); verbose_name_plural = _("سفارشات تولید"); ordering = ["-created_at"]
    def __str__(self): return f"{self.code} - {self.product.name}"


class ProductionRecord(TenantAwareModel):
    work_order = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, related_name="records")
    machine = models.ForeignKey("production.Machine", on_delete=models.SET_NULL, null=True)
    employee = models.ForeignKey("personnel.Employee", on_delete=models.SET_NULL, null=True)
    shift_date = models.ForeignKey("shift.ShiftDate", on_delete=models.SET_NULL, null=True)
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    quantity_good = models.FloatField(default=0)
    quantity_reject = models.FloatField(default=0)
    quantity_scrap = models.FloatField(default=0)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField(null=True, blank=True)
    duration_minutes = models.FloatField(default=0)
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: verbose_name = _("رکورد تولید"); verbose_name_plural = _("رکوردهای تولید"); ordering = ["-created_at"]


class ProductionDowntime(TenantAwareModel):
    machine = models.ForeignKey("production.Machine", on_delete=models.CASCADE, related_name="downtimes")
    line = models.ForeignKey("production.ProductionLine", on_delete=models.SET_NULL, null=True)
    shift_date = models.ForeignKey("shift.ShiftDate", on_delete=models.SET_NULL, null=True)
    start_time = models.DateTimeField(); end_time = models.DateTimeField(null=True, blank=True)
    duration_minutes = models.FloatField(default=0)
    reason_code = models.CharField(max_length=100, blank=True, default="")
    reason_detail = models.TextField(blank=True, default="")
    category = models.CharField(max_length=50, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: verbose_name = _("توقف تولید"); verbose_name_plural = _("توقف‌های تولید")


class QualityCheck(TenantAwareModel):
    record = models.ForeignKey(ProductionRecord, on_delete=models.CASCADE, null=True, blank=True, related_name="quality_checks")
    work_order = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, null=True, blank=True, related_name="quality_checks")
    inspector = models.ForeignKey("personnel.Employee", on_delete=models.SET_NULL, null=True)
    parameter = models.CharField(max_length=255)
    measured_value = models.FloatField(null=True, blank=True)
    target_min = models.FloatField(null=True, blank=True)
    target_max = models.FloatField(null=True, blank=True)
    result = models.CharField(max_length=20, choices=[("pass", "قبول"), ("fail", "رد"), ("rework", "بازکاری")])
    defect_code = models.CharField(max_length=100, blank=True, default="")
    notes = models.TextField(blank=True, default="")
    checked_at = models.DateTimeField(auto_now_add=True)
    class Meta: verbose_name = _("بازرسی کیفیت"); verbose_name_plural = _("بازرسی‌های کیفیت")
