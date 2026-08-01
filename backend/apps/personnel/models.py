
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class Employee(TenantAwareModel):
    POSITION_CHOICES = [
        ("factory_manager", _("مدیر کارخانه")), ("production_manager", _("مدیر تولید")),
        ("quality_manager", _("مدیر کنترل کیفیت")), ("maintenance_manager", _("مدیر تعمیرات")),
        ("warehouse_manager", _("مدیر انبار")), ("supervisor", _("سرپرست")),
        ("shift_supervisor", _("سرشیفت")), ("operator", _("اپراتور")),
        ("technician", _("تکنسین")), ("worker", _("کارگر")), ("inspector", _("بازرس")),
        ("qc", _("کنترل کیفیت")), ("warehouse_keeper", _("انباردار")),
        ("forklift_driver", _("راننده لیفتراک")), ("service_worker", _("نیروی خدمات")),
        ("admin_staff", _("کارمند اداری")), ("contractor", _("پیمانکار")),
        ("visitor", _("مهمان")), ("custom", _("سفارشی")),
    ]
    CONTRACT_CHOICES = [("permanent", _("دائم")), ("temporary", _("موقت")), ("contract", _("قراردادی")),
                        ("outsourced", _("برون‌سپاری")), ("intern", _("کارآموز"))]
    EMPLOYEE_STATUS = [("draft", _("پیش‌نویس")), ("active", _("فعال")), ("suspended", _("تعلیق")),
                       ("terminated", _("خروج")), ("archived", _("بایگانی"))]

    site = models.ForeignKey("factory.FactorySite", on_delete=models.CASCADE, related_name="employees", verbose_name=_("کارخانه"))
    code = models.CharField(max_length=50, verbose_name=_("کد پرسنلی"))
    national_id = models.CharField(max_length=20, verbose_name=_("شماره ملی"))
    first_name = models.CharField(max_length=255, verbose_name=_("نام"))
    last_name = models.CharField(max_length=255, verbose_name=_("نام خانوادگی"))
    photo = models.URLField(blank=True, default="", verbose_name=_("تصویر"))
    signature = models.URLField(blank=True, default="", verbose_name=_("امضا"))
    phone = models.CharField(max_length=20, blank=True, default="", verbose_name=_("شماره تماس"))
    address = models.TextField(blank=True, default="", verbose_name=_("آدرس"))
    position = models.CharField(max_length=30, choices=POSITION_CHOICES, default="operator", verbose_name=_("سمت"))
    contract_type = models.CharField(max_length=20, choices=CONTRACT_CHOICES, default="permanent", verbose_name=_("نوع قرارداد"))
    status = models.CharField(max_length=20, choices=EMPLOYEE_STATUS, default="active", verbose_name=_("وضعیت"))
    hire_date = models.DateField(null=True, blank=True, verbose_name=_("تاریخ استخدام"))
    termination_date = models.DateField(null=True, blank=True, verbose_name=_("تاریخ خروج"))
    department = models.ForeignKey("factory.Department", on_delete=models.SET_NULL, null=True, blank=True, related_name="employees", verbose_name=_("دپارتمان"))
    production_line = models.ForeignKey("production.ProductionLine", on_delete=models.SET_NULL, null=True, blank=True, related_name="employees", verbose_name=_("خط تولید"))
    shift_type = models.ForeignKey("shift.ShiftType", on_delete=models.SET_NULL, null=True, blank=True, related_name="employees", verbose_name=_("نوع شیفت"))
    supervisor = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True, related_name="subordinates", verbose_name=_("سرپرست مستقیم"))
    manager = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True, related_name="team_members", verbose_name=_("مدیر مستقیم"))
    specialization = models.TextField(blank=True, default="", verbose_name=_("تخصص"))
    notes = models.TextField(blank=True, default="", verbose_name=_("یادداشت‌ها"))
    is_active = models.BooleanField(default=True, verbose_name=_("فعال / غیرفعال"))

    class Meta:
        verbose_name = _("پرسنل"); verbose_name_plural = _("پرسنل"); ordering = ["last_name", "first_name"]
        unique_together = [["tenant", "code"]]
        indexes = [models.Index(fields=["site", "position"]), models.Index(fields=["site", "status"]),
                   models.Index(fields=["supervisor"]), models.Index(fields=["production_line"])]

    @property
    def full_name(self): return f"{self.first_name} {self.last_name}"
    def __str__(self): return f"{self.code} - {self.full_name}"


class EmployeeSkill(TenantAwareModel):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="skills", verbose_name=_("پرسنل"))
    skill_name = models.CharField(max_length=255, verbose_name=_("نام مهارت"))
    level = models.CharField(max_length=20, choices=[("beginner", _("مبتدی")), ("intermediate", _("متوسط")),
                       ("advanced", _("پیشرفته")), ("expert", _("متخصص"))], default="intermediate", verbose_name=_("سطح"))
    certified_date = models.DateField(null=True, blank=True, verbose_name=_("تاریخ اخذ"))
    expiry_date = models.DateField(null=True, blank=True, verbose_name=_("تاریخ انقضا"))
    certificate_file = models.URLField(blank=True, default="", verbose_name=_("فایل گواهینامه"))
    class Meta: verbose_name = _("مهارت"); verbose_name_plural = _("مهارت‌ها")
    def __str__(self): return f"{self.employee} - {self.skill_name}"


class EmployeeEducation(TenantAwareModel):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="education", verbose_name=_("پرسنل"))
    degree = models.CharField(max_length=100, verbose_name=_("مدرک"))
    field = models.CharField(max_length=255, verbose_name=_("رشته"))
    institution = models.CharField(max_length=255, verbose_name=_("موسسه"))
    graduation_year = models.IntegerField(null=True, blank=True, verbose_name=_("سال فارغ‌التحصیلی"))
    class Meta: verbose_name = _("تحصیلات"); verbose_name_plural = _("تحصیلات")
