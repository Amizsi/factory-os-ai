
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class Company(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام شرکت"))
    code = models.SlugField(max_length=100, verbose_name=_("کد"))
    tax_id = models.CharField(max_length=100, blank=True, default="", verbose_name=_("شناسه مالیاتی"))
    logo = models.URLField(blank=True, default="", verbose_name=_("لوگو"))
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))
    class Meta: verbose_name = _("شرکت"); verbose_name_plural = _("شرکت‌ها"); ordering = ["name"]
    def __str__(self): return self.name


class FactorySite(TenantAwareModel):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="sites", verbose_name=_("شرکت"))
    name = models.CharField(max_length=255, verbose_name=_("نام کارخانه"))
    code = models.SlugField(max_length=100, verbose_name=_("کد"))
    address = models.TextField(blank=True, default="", verbose_name=_("آدرس"))
    timezone = models.CharField(max_length=50, default="Asia/Tehran", verbose_name=_("منطقه زمانی"))
    lat = models.FloatField(null=True, blank=True, verbose_name=_("عرض جغرافیایی"))
    lng = models.FloatField(null=True, blank=True, verbose_name=_("طول جغرافیایی"))
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))
    class Meta: verbose_name = _("کارخانه"); verbose_name_plural = _("کارخانه‌ها"); ordering = ["name"]
    def __str__(self): return f"{self.company.name} - {self.name}"


class Building(TenantAwareModel):
    site = models.ForeignKey(FactorySite, on_delete=models.CASCADE, related_name="buildings", verbose_name=_("کارخانه"))
    name = models.CharField(max_length=255, verbose_name=_("نام ساختمان"))
    code = models.SlugField(max_length=100, verbose_name=_("کد"))
    location = models.CharField(max_length=255, blank=True, default="", verbose_name=_("موقعیت"))
    class Meta: verbose_name = _("ساختمان"); verbose_name_plural = _("ساختمان‌ها"); ordering = ["name"]
    def __str__(self): return f"{self.site.name} - {self.name}"


class Floor(TenantAwareModel):
    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name="floors", verbose_name=_("ساختمان"))
    name = models.CharField(max_length=255, verbose_name=_("نام طبقه"))
    level = models.IntegerField(default=0, verbose_name=_("شماره طبقه"))
    class Meta: verbose_name = _("طبقه"); verbose_name_plural = _("طبقات"); ordering = ["level"]


class Department(TenantAwareModel):
    site = models.ForeignKey(FactorySite, on_delete=models.CASCADE, related_name="departments", verbose_name=_("کارخانه"))
    name = models.CharField(max_length=255, verbose_name=_("نام دپارتمان"))
    code = models.SlugField(max_length=100, verbose_name=_("کد"))
    parent = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True, related_name="children", verbose_name=_("دپارتمان والد"))
    manager = models.ForeignKey("personnel.Employee", on_delete=models.SET_NULL, null=True, blank=True, related_name="managed_departments", verbose_name=_("مدیر"))
    class Meta: verbose_name = _("دپارتمان"); verbose_name_plural = _("دپارتمان‌ها"); ordering = ["name"]
    def __str__(self): return self.name


class Section(TenantAwareModel):
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name="sections", verbose_name=_("دپارتمان"))
    name = models.CharField(max_length=255, verbose_name=_("نام بخش"))
    code = models.SlugField(max_length=100, verbose_name=_("کد"))
    class Meta: verbose_name = _("بخش"); verbose_name_plural = _("بخش‌ها"); ordering = ["name"]


class ProductionHall(TenantAwareModel):
    site = models.ForeignKey(FactorySite, on_delete=models.CASCADE, related_name="halls", verbose_name=_("کارخانه"))
    name = models.CharField(max_length=255, verbose_name=_("نام سالن"))
    code = models.SlugField(max_length=100, verbose_name=_("کد"))
    area_sqm = models.FloatField(null=True, blank=True, verbose_name=_("مساحت (متر مربع)"))
    class Meta: verbose_name = _("سالن تولید"); verbose_name_plural = _("سالن‌های تولید"); ordering = ["name"]
