
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class ProductionLine(TenantAwareModel):
    LINE_TYPES = [("assembly", _("مونتاژ")), ("process", _("فرآیندی")), ("packaging", _("بسته‌بندی")), ("mixed", _("ترکیبی"))]
    LINE_STATUS = [("active", _("فعال")), ("inactive", _("غیرفعال")), ("maintenance", _("نگهداری")), ("retired", _("بازنشسته"))]

    hall = models.ForeignKey("factory.ProductionHall", on_delete=models.CASCADE, related_name="lines", verbose_name=_("سالن"))
    name = models.CharField(max_length=255, verbose_name=_("نام خط"))
    code = models.SlugField(max_length=100, verbose_name=_("کد خط"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    line_type = models.CharField(max_length=20, choices=LINE_TYPES, default="assembly", verbose_name=_("نوع خط"))
    status = models.CharField(max_length=20, choices=LINE_STATUS, default="active", verbose_name=_("وضعیت"))
    capacity_per_hour = models.FloatField(default=0, verbose_name=_("ظرفیت (عدد در ساعت)"))
    target_oee = models.FloatField(default=85.0, verbose_name=_("هدف OEE (%)"))
    supervisor = models.ForeignKey("personnel.Employee", on_delete=models.SET_NULL, null=True, blank=True, related_name="supervised_lines", verbose_name=_("سرپرست"))
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))
    class Meta: verbose_name = _("خط تولید"); verbose_name_plural = _("خطوط تولید"); ordering = ["name"]
    def __str__(self): return self.name


class WorkCell(TenantAwareModel):
    line = models.ForeignKey(ProductionLine, on_delete=models.CASCADE, related_name="work_cells", verbose_name=_("خط تولید"))
    name = models.CharField(max_length=255, verbose_name=_("نام ایستگاه"))
    code = models.SlugField(max_length=100, verbose_name=_("کد"))
    class Meta: verbose_name = _("ایستگاه کاری"); verbose_name_plural = _("ایستگاه‌های کاری"); ordering = ["name"]


class MachineGroup(TenantAwareModel):
    line = models.ForeignKey(ProductionLine, on_delete=models.CASCADE, related_name="machine_groups", verbose_name=_("خط تولید"))
    name = models.CharField(max_length=255, verbose_name=_("نام گروه"))
    code = models.SlugField(max_length=100, verbose_name=_("کد"))
    class Meta: verbose_name = _("گروه دستگاه"); verbose_name_plural = _("گروه‌های دستگاه"); ordering = ["name"]


class Machine(TenantAwareModel):
    MACHINE_STATUS = [("running", _("در حال کار")), ("idle", _("بیکار")), ("down", _("خراب")),
                      ("maintenance", _("نگهداری")), ("setup", _("تغییر خط")), ("disabled", _("غیرفعال"))]

    group = models.ForeignKey(MachineGroup, on_delete=models.SET_NULL, null=True, blank=True, related_name="machines", verbose_name=_("گروه دستگاه"))
    line = models.ForeignKey(ProductionLine, on_delete=models.CASCADE, related_name="machines", verbose_name=_("خط تولید"))
    name = models.CharField(max_length=255, verbose_name=_("نام دستگاه"))
    code = models.SlugField(max_length=100, verbose_name=_("کد دستگاه"))
    brand = models.CharField(max_length=255, blank=True, default="", verbose_name=_("برند"))
    model = models.CharField(max_length=255, blank=True, default="", verbose_name=_("مدل"))
    serial = models.CharField(max_length=255, blank=True, default="", verbose_name=_("سریال"))
    year = models.IntegerField(null=True, blank=True, verbose_name=_("سال ساخت"))
    capacity = models.FloatField(default=0, verbose_name=_("ظرفیت"))
    power_kw = models.FloatField(null=True, blank=True, verbose_name=_("توان (kW)"))
    voltage = models.CharField(max_length=50, blank=True, default="", verbose_name=_("ولتاژ"))
    amperage = models.CharField(max_length=50, blank=True, default="", verbose_name=_("آمپر"))
    status = models.CharField(max_length=20, choices=MACHINE_STATUS, default="idle", verbose_name=_("وضعیت"))
    plc_tag_prefix = models.CharField(max_length=255, blank=True, default="", verbose_name=_("پیشوند Tag PLC"))
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))
    image = models.URLField(blank=True, default="", verbose_name=_("تصویر"))
    notes = models.TextField(blank=True, default="", verbose_name=_("یادداشت‌ها"))
    class Meta:
        verbose_name = _("دستگاه"); verbose_name_plural = _("دستگاه‌ها"); ordering = ["name"]
        indexes = [models.Index(fields=["line", "status"]), models.Index(fields=["status"])]
    def __str__(self): return f"{self.code} - {self.name}"


class MachineSensor(TenantAwareModel):
    machine = models.ForeignKey(Machine, on_delete=models.CASCADE, related_name="sensors", verbose_name=_("دستگاه"))
    name = models.CharField(max_length=255, verbose_name=_("نام سنسور"))
    tag = models.CharField(max_length=255, blank=True, default="", verbose_name=_("Tag PLC"))
    data_type = models.CharField(max_length=20, default="float", verbose_name=_("نوع داده"))
    unit = models.CharField(max_length=50, blank=True, default="", verbose_name=_("واحد"))
    class Meta: verbose_name = _("سنسور"); verbose_name_plural = _("سنسورها")


class MachineDocument(TenantAwareModel):
    machine = models.ForeignKey(Machine, on_delete=models.CASCADE, related_name="documents", verbose_name=_("دستگاه"))
    title = models.CharField(max_length=255, verbose_name=_("عنوان"))
    file = models.URLField(verbose_name=_("فایل"))
    doc_type = models.CharField(max_length=50, blank=True, default="", verbose_name=_("نوع"))
    class Meta: verbose_name = _("مستند دستگاه"); verbose_name_plural = _("مستندات دستگاه")
