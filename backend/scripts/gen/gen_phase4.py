# FactoryOS Phase 4 Backend Generator
# Manufacturing Execution Core — 9 new Django apps

import os

BASE = os.path.dirname(os.path.abspath(__file__))
APPS_DIR = os.path.join(BASE, "apps")

APP_NAMES = ["factory", "personnel", "shift", "production", "manufacturing", "kpi_engine", "attendance", "tasks", "rules"]

def w(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"  OK {os.path.relpath(path, BASE)}")

def make_app(name, models, serializers, views, urls, admin, apps_config):
    base = os.path.join(APPS_DIR, name)
    w(os.path.join(base, "__init__.py"), "")
    w(os.path.join(base, "apps.py"), apps_config)
    w(os.path.join(base, "models.py"), models)
    w(os.path.join(base, "serializers.py"), serializers)
    w(os.path.join(base, "views.py"), views)
    w(os.path.join(base, "urls.py"), urls)
    w(os.path.join(base, "admin.py"), admin)


# ═══════════════════════════════════════════════
# 1. FACTORY — Organization Structure
# ═══════════════════════════════════════════════

FACTORY_MODELS = '''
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
'''

FACTORY_SERIALIZERS = '''
from rest_framework import serializers
from .models import Company, FactorySite, Building, Floor, Department, Section, ProductionHall


class CompanySerializer(serializers.ModelSerializer):
    class Meta: model = Company; fields = "__all__"; read_only_fields = ["tenant", "created_at", "updated_at"]


class FactorySiteSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source="company.name", read_only=True)
    class Meta: model = FactorySite; fields = "__all__"; read_only_fields = ["tenant", "created_at", "updated_at"]


class BuildingSerializer(serializers.ModelSerializer):
    class Meta: model = Building; fields = "__all__"; read_only_fields = ["tenant", "created_at", "updated_at"]


class FloorSerializer(serializers.ModelSerializer):
    class Meta: model = Floor; fields = "__all__"; read_only_fields = ["tenant", "created_at", "updated_at"]


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta: model = Department; fields = "__all__"; read_only_fields = ["tenant", "created_at", "updated_at"]


class SectionSerializer(serializers.ModelSerializer):
    class Meta: model = Section; fields = "__all__"; read_only_fields = ["tenant", "created_at", "updated_at"]


class ProductionHallSerializer(serializers.ModelSerializer):
    class Meta: model = ProductionHall; fields = "__all__"; read_only_fields = ["tenant", "created_at", "updated_at"]


class OrgTreeSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    type = serializers.CharField()
    name = serializers.CharField()
    code = serializers.CharField()
    children = serializers.ListField(child=serializers.DictField(), default=[])
'''

FACTORY_VIEWS = '''
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Company, FactorySite, Building, Floor, Department, Section, ProductionHall
from .serializers import (
    CompanySerializer, FactorySiteSerializer, BuildingSerializer, FloorSerializer,
    DepartmentSerializer, SectionSerializer, ProductionHallSerializer, OrgTreeSerializer,
)


class CompanyViewSet(viewsets.ModelViewSet):
    serializer_class = CompanySerializer; permission_classes = [IsAuthenticated]
    def get_queryset(self): return Company.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class FactorySiteViewSet(viewsets.ModelViewSet):
    serializer_class = FactorySiteSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["company"]
    def get_queryset(self): return FactorySite.objects.filter(tenant=self.request.tenant).select_related("company")
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class BuildingViewSet(viewsets.ModelViewSet):
    serializer_class = BuildingSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["site"]
    def get_queryset(self): return Building.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class FloorViewSet(viewsets.ModelViewSet):
    serializer_class = FloorSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["building"]
    def get_queryset(self): return Floor.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class DepartmentViewSet(viewsets.ModelViewSet):
    serializer_class = DepartmentSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["site", "parent"]
    def get_queryset(self): return Department.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class SectionViewSet(viewsets.ModelViewSet):
    serializer_class = SectionSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["department"]
    def get_queryset(self): return Section.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class ProductionHallViewSet(viewsets.ModelViewSet):
    serializer_class = ProductionHallSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["site"]
    def get_queryset(self): return ProductionHall.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class OrgTreeViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    def list(self, request):
        tenant = request.tenant
        data = []
        for site in FactorySite.objects.filter(tenant=tenant):
            site_data = {"id": str(site.id), "type": "site", "name": site.name, "code": site.code, "children": []}
            for hall in ProductionHall.objects.filter(tenant=tenant, site=site):
                site_data["children"].append({"id": str(hall.id), "type": "hall", "name": hall.name, "code": hall.code, "children": []})
            for dept in Department.objects.filter(tenant=tenant, site=site):
                site_data["children"].append({"id": str(dept.id), "type": "department", "name": dept.name, "code": dept.code, "children": []})
            data.append(site_data)
        return Response(data)
'''

FACTORY_URLS = '''
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"companies", views.CompanyViewSet)
router.register(r"factory-sites", views.FactorySiteViewSet)
router.register(r"buildings", views.BuildingViewSet)
router.register(r"floors", views.FloorViewSet)
router.register(r"departments", views.DepartmentViewSet)
router.register(r"sections", views.SectionViewSet)
router.register(r"production-halls", views.ProductionHallViewSet)

urlpatterns = router.urls + [
    path("org-tree/", views.OrgTreeViewSet.as_view({"get": "list"}), name="org-tree"),
]
'''

FACTORY_ADMIN = '''
from django.contrib import admin
from .models import Company, FactorySite, Building, Floor, Department, Section, ProductionHall
admin.site.register(Company); admin.site.register(FactorySite); admin.site.register(Building)
admin.site.register(Floor); admin.site.register(Department); admin.site.register(Section); admin.site.register(ProductionHall)
'''

FACTORY_APPS = '''
from django.apps import AppConfig
class FactoryConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"; name = "apps.factory"; verbose_name = "Factory Structure"
'''


# ═══════════════════════════════════════════════
# 2. PERSONNEL — HR Management
# ═══════════════════════════════════════════════

PERSONNEL_MODELS = '''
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
'''

PERSONNEL_SERIALIZERS = '''
from rest_framework import serializers
from .models import Employee, EmployeeSkill, EmployeeEducation


class EmployeeSkillSerializer(serializers.ModelSerializer):
    class Meta: model = EmployeeSkill; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class EmployeeEducationSerializer(serializers.ModelSerializer):
    class Meta: model = EmployeeEducation; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class EmployeeListSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    site_name = serializers.CharField(source="site.name", read_only=True)
    supervisor_name = serializers.CharField(source="supervisor.full_name", read_only=True)
    class Meta:
        model = Employee
        fields = ["id", "code", "first_name", "last_name", "full_name", "position", "site_name",
                  "supervisor_name", "phone", "status", "is_active", "hire_date", "created_at"]


class EmployeeDetailSerializer(serializers.ModelSerializer):
    skills = EmployeeSkillSerializer(many=True, read_only=True)
    education = EmployeeEducationSerializer(many=True, read_only=True)
    full_name = serializers.CharField(read_only=True)
    class Meta:
        model = Employee
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]
'''

PERSONNEL_VIEWS = '''
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q, Count
from .models import Employee, EmployeeSkill, EmployeeEducation
from .serializers import EmployeeListSerializer, EmployeeDetailSerializer, EmployeeSkillSerializer, EmployeeEducationSerializer


class EmployeeViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filterset_fields = ["site", "position", "status", "department", "production_line", "is_active"]
    search_fields = ["first_name", "last_name", "code", "national_id", "phone"]

    def get_serializer_class(self):
        if self.action == "list": return EmployeeListSerializer
        return EmployeeDetailSerializer

    def get_queryset(self):
        return Employee.objects.filter(tenant=self.request.tenant).select_related("site", "supervisor", "department")

    def perform_create(self, s): s.save(tenant=self.request.tenant)

    @action(detail=False, methods=["get"])
    def org_chart(self, request):
        tenant = request.tenant
        supervisors = Employee.objects.filter(tenant=tenant, supervisor__isnull=True, status="active")
        def build_tree(emp):
            children = Employee.objects.filter(tenant=tenant, supervisor=emp, status="active")
            return {"id": str(emp.id), "name": emp.full_name, "position": emp.get_position_display(),
                    "code": emp.code, "photo": emp.photo, "children": [build_tree(c) for c in children]}
        return Response([build_tree(s) for s in supervisors])

    @action(detail=False, methods=["get"])
    def directory(self, request):
        tenant = request.tenant; q = request.query_params.get("q", "")
        qs = Employee.objects.filter(tenant=tenant, status="active")
        if q: qs = qs.filter(Q(first_name__icontains=q) | Q(last_name__icontains=q) | Q(code__icontains=q))
        return Response(EmployeeListSerializer(qs[:50], many=True).data)


class EmployeeSkillViewSet(viewsets.ModelViewSet):
    serializer_class = EmployeeSkillSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["employee", "level"]
    def get_queryset(self): return EmployeeSkill.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class EmployeeEducationViewSet(viewsets.ModelViewSet):
    serializer_class = EmployeeEducationSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["employee"]
    def get_queryset(self): return EmployeeEducation.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)
'''

PERSONNEL_URLS = '''
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"employees", views.EmployeeViewSet)
router.register(r"employee-skills", views.EmployeeSkillViewSet)
router.register(r"employee-education", views.EmployeeEducationViewSet)
urlpatterns = router.urls
'''

PERSONNEL_ADMIN = '''
from django.contrib import admin
from .models import Employee, EmployeeSkill, EmployeeEducation
admin.site.register(Employee); admin.site.register(EmployeeSkill); admin.site.register(EmployeeEducation)
'''

PERSONNEL_APPS = '''
from django.apps import AppConfig
class PersonnelConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"; name = "apps.personnel"; verbose_name = "Personnel Management"
'''


# ═══════════════════════════════════════════════
# 3. SHIFT — Shift Management
# ═══════════════════════════════════════════════

SHIFT_MODELS = '''
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class ShiftType(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام شیفت"))
    code = models.SlugField(max_length=100, verbose_name=_("کد"))
    start_time = models.TimeField(verbose_name=_("ساعت شروع"))
    end_time = models.TimeField(verbose_name=_("ساعت پایان"))
    break_start = models.TimeField(null=True, blank=True, verbose_name=_("شروع استراحت"))
    break_end = models.TimeField(null=True, blank=True, verbose_name=_("پایان استراحت"))
    is_rotational = models.BooleanField(default=False, verbose_name=_("چرخشی"))
    color = models.CharField(max_length=7, default="#3b82f6", verbose_name=_("رنگ نمایش"))
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))
    class Meta: verbose_name = _("نوع شیفت"); verbose_name_plural = _("انواع شیفت"); ordering = ["start_time"]
    def __str__(self): return self.name


class ShiftCalendar(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام تقویم"))
    year = models.IntegerField(verbose_name=_("سال"))
    month = models.IntegerField(verbose_name=_("ماه"))
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))
    class Meta: verbose_name = _("تقویم شیفت"); verbose_name_plural = _("تقویم‌های شیفت"); unique_together = [["tenant", "year", "month"]]
    def __str__(self): return f"{self.name} ({self.year}/{self.month})"


class ShiftDate(TenantAwareModel):
    calendar = models.ForeignKey(ShiftCalendar, on_delete=models.CASCADE, related_name="dates", verbose_name=_("تقویم"))
    date = models.DateField(verbose_name=_("تاریخ"))
    shift_type = models.ForeignKey(ShiftType, on_delete=models.CASCADE, verbose_name=_("نوع شیفت"))
    is_holiday = models.BooleanField(default=False, verbose_name=_("تعطیل"))
    is_overtime = models.BooleanField(default=False, verbose_name=_("اضافه کاری"))
    notes = models.TextField(blank=True, default="", verbose_name=_("یادداشت"))
    class Meta: verbose_name = _("روز شیفت"); verbose_name_plural = _("روزهای شیفت"); unique_together = [["calendar", "date"]]
    def __str__(self): return f"{self.date} - {self.shift_type.name}"


class ShiftAssignment(TenantAwareModel):
    shift_date = models.ForeignKey(ShiftDate, on_delete=models.CASCADE, related_name="assignments", verbose_name=_("روز شیفت"))
    employee = models.ForeignKey("personnel.Employee", on_delete=models.CASCADE, related_name="shift_assignments", verbose_name=_("پرسنل"))
    production_line = models.ForeignKey("production.ProductionLine", on_delete=models.SET_NULL, null=True, blank=True, related_name="shift_assignments", verbose_name=_("خط تولید"))
    machine = models.ForeignKey("production.Machine", on_delete=models.SET_NULL, null=True, blank=True, related_name="shift_assignments", verbose_name=_("دستگاه"))
    role = models.CharField(max_length=50, blank=True, default="", verbose_name=_("نقش"))
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))
    assigned_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ ثبت"))
    class Meta: verbose_name = _("اختصاص شیفت"); verbose_name_plural = _("اختصاصات شیفت"); unique_together = [["shift_date", "employee"]]
    def __str__(self): return f"{self.employee} - {self.shift_date}"


class ShiftSwap(TenantAwareModel):
    STATUS = [("pending", _("در انتظار")), ("approved", _("تأیید")), ("rejected", _("رد")), ("cancelled", _("لغو"))]
    from_employee = models.ForeignKey("personnel.Employee", on_delete=models.CASCADE, related_name="swap_requests_sent", verbose_name=_("از"))
    to_employee = models.ForeignKey("personnel.Employee", on_delete=models.CASCADE, related_name="swap_requests_received", verbose_name=_("به"))
    shift_date = models.ForeignKey(ShiftDate, on_delete=models.CASCADE, verbose_name=_("روز شیفت"))
    reason = models.TextField(verbose_name=_("دلیل"))
    status = models.CharField(max_length=20, choices=STATUS, default="pending", verbose_name=_("وضعیت"))
    approved_by = models.ForeignKey("personnel.Employee", on_delete=models.SET_NULL, null=True, blank=True, related_name="swap_approvals", verbose_name=_("تأیید شده توسط"))
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: verbose_name = _("تعویض شیفت"); verbose_name_plural = _("تعویض شیفت‌ها")


class ShiftException(TenantAwareModel):
    TYPES = [("absence", _("غیبت")), ("leave", _("مرخصی")), ("mission", _("ماموریت")), ("sick", _("بیماری")), ("other", _("سایر"))]
    employee = models.ForeignKey("personnel.Employee", on_delete=models.CASCADE, related_name="shift_exceptions", verbose_name=_("پرسنل"))
    start_date = models.DateField(verbose_name=_("تاریخ شروع"))
    end_date = models.DateField(verbose_name=_("تاریخ پایان"))
    exception_type = models.CharField(max_length=20, choices=TYPES, verbose_name=_("نوع"))
    reason = models.TextField(verbose_name=_("دلیل"))
    document = models.URLField(blank=True, default="", verbose_name=_("مدرک"))
    approved_by = models.ForeignKey("personnel.Employee", on_delete=models.SET_NULL, null=True, blank=True, related_name="exception_approvals", verbose_name=_("تأیید شده توسط"))
    status = models.CharField(max_length=20, choices=[("pending", "در انتظار"), ("approved", "تأیید"), ("rejected", "رد")], default="pending")
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: verbose_name = _("استثنای شیفت"); verbose_name_plural = _("استثناهای شیفت")
'''

SHIFT_SERIALIZERS = '''
from rest_framework import serializers
from .models import ShiftType, ShiftCalendar, ShiftDate, ShiftAssignment, ShiftSwap, ShiftException


class ShiftTypeSerializer(serializers.ModelSerializer):
    class Meta: model = ShiftType; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class ShiftCalendarSerializer(serializers.ModelSerializer):
    class Meta: model = ShiftCalendar; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class ShiftDateSerializer(serializers.ModelSerializer):
    shift_type_name = serializers.CharField(source="shift_type.name", read_only=True)
    class Meta: model = ShiftDate; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class ShiftAssignmentSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    shift_date_str = serializers.CharField(source="shift_date.date", read_only=True)
    class Meta: model = ShiftAssignment; fields = "__all__"; read_only_fields = ["tenant", "assigned_at"]


class ShiftSwapSerializer(serializers.ModelSerializer):
    class Meta: model = ShiftSwap; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class ShiftExceptionSerializer(serializers.ModelSerializer):
    class Meta: model = ShiftException; fields = "__all__"; read_only_fields = ["tenant", "created_at"]
'''

SHIFT_VIEWS = '''
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import ShiftType, ShiftCalendar, ShiftDate, ShiftAssignment, ShiftSwap, ShiftException
from .serializers import (
    ShiftTypeSerializer, ShiftCalendarSerializer, ShiftDateSerializer,
    ShiftAssignmentSerializer, ShiftSwapSerializer, ShiftExceptionSerializer,
)


class ShiftTypeViewSet(viewsets.ModelViewSet):
    serializer_class = ShiftTypeSerializer; permission_classes = [IsAuthenticated]
    def get_queryset(self): return ShiftType.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class ShiftCalendarViewSet(viewsets.ModelViewSet):
    serializer_class = ShiftCalendarSerializer; permission_classes = [IsAuthenticated]
    def get_queryset(self): return ShiftCalendar.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class ShiftDateViewSet(viewsets.ModelViewSet):
    serializer_class = ShiftDateSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["calendar", "shift_type", "date", "is_holiday"]
    def get_queryset(self): return ShiftDate.objects.filter(tenant=self.request.tenant).select_related("shift_type")
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class ShiftAssignmentViewSet(viewsets.ModelViewSet):
    serializer_class = ShiftAssignmentSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["shift_date", "employee", "production_line", "machine"]
    def get_queryset(self):
        return ShiftAssignment.objects.filter(tenant=self.request.tenant).select_related("employee", "shift_date")
    def perform_create(self, s): s.save(tenant=self.request.tenant)

    @action(detail=False, methods=["post"])
    def auto_assign(self, request):
        from .services import auto_assign_shifts
        result = auto_assign_shifts(request.tenant, request.data)
        return Response(result)


class ShiftSwapViewSet(viewsets.ModelViewSet):
    serializer_class = ShiftSwapSerializer; permission_classes = [IsAuthenticated]
    def get_queryset(self): return ShiftSwap.objects.filter(tenant=self.request.tenant)

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        swap = self.get_object(); swap.status = "approved"; swap.approved_by = request.user.employee; swap.save()
        return Response(ShiftSwapSerializer(swap).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        swap = self.get_object(); swap.status = "rejected"; swap.save()
        return Response(ShiftSwapSerializer(swap).data)


class ShiftExceptionViewSet(viewsets.ModelViewSet):
    serializer_class = ShiftExceptionSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["employee", "exception_type", "status"]
    def get_queryset(self): return ShiftException.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)
'''

SHIFT_URLS = '''
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"shift-types", views.ShiftTypeViewSet)
router.register(r"shift-calendars", views.ShiftCalendarViewSet)
router.register(r"shift-dates", views.ShiftDateViewSet)
router.register(r"shift-assignments", views.ShiftAssignmentViewSet)
router.register(r"shift-swaps", views.ShiftSwapViewSet)
router.register(r"shift-exceptions", views.ShiftExceptionViewSet)
urlpatterns = router.urls
'''

SHIFT_ADMIN = '''
from django.contrib import admin
from .models import ShiftType, ShiftCalendar, ShiftDate, ShiftAssignment, ShiftSwap, ShiftException
admin.site.register(ShiftType); admin.site.register(ShiftCalendar); admin.site.register(ShiftDate)
admin.site.register(ShiftAssignment); admin.site.register(ShiftSwap); admin.site.register(ShiftException)
'''

SHIFT_APPS = '''
from django.apps import AppConfig
class ShiftConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"; name = "apps.shift"; verbose_name = "Shift Management"
'''


# ═══════════════════════════════════════════════
# 4. PRODUCTION — Lines & Machines
# ═══════════════════════════════════════════════

PRODUCTION_MODELS = '''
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
    status = models.CharField(max_length="20", choices=LINE_STATUS, default="active", verbose_name=_("وضعیت"))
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
'''

PRODUCTION_SERIALIZERS = '''
from rest_framework import serializers
from .models import ProductionLine, WorkCell, MachineGroup, Machine, MachineSensor, MachineDocument


class ProductionLineSerializer(serializers.ModelSerializer):
    class Meta: model = ProductionLine; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class WorkCellSerializer(serializers.ModelSerializer):
    class Meta: model = WorkCell; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class MachineGroupSerializer(serializers.ModelSerializer):
    class Meta: model = MachineGroup; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class MachineSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    class Meta: model = Machine; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class MachineSensorSerializer(serializers.ModelSerializer):
    class Meta: model = MachineSensor; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class MachineDocumentSerializer(serializers.ModelSerializer):
    class Meta: model = MachineDocument; fields = "__all__"; read_only_fields = ["tenant", "created_at"]
'''

PRODUCTION_VIEWS = '''
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count
from .models import ProductionLine, WorkCell, MachineGroup, Machine, MachineSensor, MachineDocument
from .serializers import (
    ProductionLineSerializer, WorkCellSerializer, MachineGroupSerializer,
    MachineSerializer, MachineSensorSerializer, MachineDocumentSerializer,
)


class ProductionLineViewSet(viewsets.ModelViewSet):
    serializer_class = ProductionLineSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["hall", "line_type", "status"]
    def get_queryset(self):
        return ProductionLine.objects.filter(tenant=self.request.tenant).prefetch_related("machines")
    def perform_create(self, s): s.save(tenant=self.request.tenant)

    @action(detail=True, methods=["get"])
    def dashboard(self, request, pk=None):
        line = self.get_object()
        machine_count = line.machines.count()
        active_machines = line.machines.filter(status="running").count()
        return Response({"id": str(line.id), "name": line.name, "machine_count": machine_count,
                         "active_machines": active_machines, "capacity": line.capacity_per_hour})


class WorkCellViewSet(viewsets.ModelViewSet):
    serializer_class = WorkCellSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["line"]
    def get_queryset(self): return WorkCell.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class MachineGroupViewSet(viewsets.ModelViewSet):
    serializer_class = MachineGroupSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["line"]
    def get_queryset(self): return MachineGroup.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class MachineViewSet(viewsets.ModelViewSet):
    serializer_class = MachineSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["line", "group", "status", "brand"]
    search_fields = ["name", "code", "serial", "brand", "model"]
    def get_queryset(self):
        return Machine.objects.filter(tenant=self.request.tenant).select_related("line", "group")
    def perform_create(self, s): s.save(tenant=self.request.tenant)

    @action(detail=True, methods=["post"])
    def status(self, request, pk=None):
        machine = self.get_object(); new_status = request.data.get("status")
        if new_status not in dict(Machine.MACHINE_STATUS): return Response({"error": "Invalid status"}, status=400)
        machine.status = new_status; machine.save()
        return Response(MachineSerializer(machine).data)


class MachineSensorViewSet(viewsets.ModelViewSet):
    serializer_class = MachineSensorSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["machine"]
    def get_queryset(self): return MachineSensor.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class MachineDocumentViewSet(viewsets.ModelViewSet):
    serializer_class = MachineDocumentSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["machine"]
    def get_queryset(self): return MachineDocument.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)
'''

PRODUCTION_URLS = '''
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"production-lines", views.ProductionLineViewSet)
router.register(r"work-cells", views.WorkCellViewSet)
router.register(r"machine-groups", views.MachineGroupViewSet)
router.register(r"machines", views.MachineViewSet)
router.register(r"machine-sensors", views.MachineSensorViewSet)
router.register(r"machine-documents", views.MachineDocumentViewSet)
urlpatterns = router.urls
'''

PRODUCTION_ADMIN = '''
from django.contrib import admin
from .models import ProductionLine, WorkCell, MachineGroup, Machine, MachineSensor, MachineDocument
admin.site.register(ProductionLine); admin.site.register(WorkCell); admin.site.register(MachineGroup)
admin.site.register(Machine); admin.site.register(MachineSensor); admin.site.register(MachineDocument)
'''

PRODUCTION_APPS = '''
from django.apps import AppConfig
class ProductionConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"; name = "apps.production"; verbose_name = "Production Lines & Machines"
'''


# ═══════════════════════════════════════════════
# 5. MANUFACTURING — Production Core
# ═══════════════════════════════════════════════

MANUFACTURING_MODELS = '''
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
    class Meta: verbose_name = "BOM"; verbose_name_plural = "BOM\u200cها"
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
'''

MANUFACTURING_SERIALIZERS = '''
from rest_framework import serializers
from .models import Product, ProductCategory, Recipe, RecipeMaterial, BOM, BOMMaterial, Material, MaterialBatch, WorkOrder, ProductionRecord, ProductionDowntime, QualityCheck


class ProductCategorySerializer(serializers.ModelSerializer):
    class Meta: model = ProductCategory; fields = "__all__"; read_only_fields = ["tenant"]


class ProductSerializer(serializers.ModelSerializer):
    class Meta: model = Product; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class RecipeSerializer(serializers.ModelSerializer):
    class Meta: model = Recipe; fields = "__all__"; read_only_fields = ["tenant"]


class BOMSerializer(serializers.ModelSerializer):
    class Meta: model = BOM; fields = "__all__"; read_only_fields = ["tenant"]


class MaterialSerializer(serializers.ModelSerializer):
    class Meta: model = Material; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class MaterialBatchSerializer(serializers.ModelSerializer):
    class Meta: model = MaterialBatch; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class WorkOrderListSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    line_name = serializers.CharField(source="production_line.name", read_only=True)
    class Meta: model = WorkOrder; fields = ["id", "code", "product_name", "quantity", "priority", "status", "line_name", "scheduled_start", "scheduled_end", "quantity_produced"]


class WorkOrderDetailSerializer(serializers.ModelSerializer):
    class Meta: model = WorkOrder; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class ProductionRecordSerializer(serializers.ModelSerializer):
    class Meta: model = ProductionRecord; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class ProductionDowntimeSerializer(serializers.ModelSerializer):
    class Meta: model = ProductionDowntime; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class QualityCheckSerializer(serializers.ModelSerializer):
    class Meta: model = QualityCheck; fields = "__all__"; read_only_fields = ["tenant", "checked_at"]
'''

MANUFACTURING_VIEWS = '''
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.db.models import Sum, Count, Avg
from .models import Product, ProductCategory, Recipe, BOM, Material, MaterialBatch, WorkOrder, ProductionRecord, ProductionDowntime, QualityCheck
from .serializers import (
    ProductCategorySerializer, ProductSerializer, RecipeSerializer, BOMSerializer,
    MaterialSerializer, MaterialBatchSerializer, WorkOrderListSerializer, WorkOrderDetailSerializer,
    ProductionRecordSerializer, ProductionDowntimeSerializer, QualityCheckSerializer,
)


class ProductCategoryViewSet(viewsets.ModelViewSet):
    serializer_class = ProductCategorySerializer; permission_classes = [IsAuthenticated]
    def get_queryset(self): return ProductCategory.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["category", "product_type", "is_active"]; search_fields = ["name", "code"]
    def get_queryset(self): return Product.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class RecipeViewSet(viewsets.ModelViewSet):
    serializer_class = RecipeSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["product", "is_active"]
    def get_queryset(self): return Recipe.objects.filter(tenant=self.request.tenant).prefetch_related("materials")
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class BOMViewSet(viewsets.ModelViewSet):
    serializer_class = BOMSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["product", "is_active"]
    def get_queryset(self): return BOM.objects.filter(tenant=self.request.tenant).prefetch_related("materials")
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class MaterialViewSet(viewsets.ModelViewSet):
    serializer_class = MaterialSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["material_type", "is_active"]; search_fields = ["name", "code"]
    def get_queryset(self): return Material.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class MaterialBatchViewSet(viewsets.ModelViewSet):
    serializer_class = MaterialBatchSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["material", "status"]
    def get_queryset(self): return MaterialBatch.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class WorkOrderViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filterset_fields = ["status", "priority", "production_line", "product", "operator"]
    search_fields = ["code"]

    def get_serializer_class(self):
        if self.action == "list": return WorkOrderListSerializer
        return WorkOrderDetailSerializer

    def get_queryset(self):
        return WorkOrder.objects.filter(tenant=self.request.tenant).select_related("product", "production_line")

    def perform_create(self, s): s.save(tenant=self.request.tenant)

    @action(detail=True, methods=["post"])
    def start(self, request, pk=None):
        wo = self.get_object(); wo.status = "in_progress"; wo.actual_start = timezone.now(); wo.save()
        return Response(WorkOrderDetailSerializer(wo).data)

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        wo = self.get_object(); wo.status = "completed"; wo.actual_end = timezone.now(); wo.save()
        return Response(WorkOrderDetailSerializer(wo).data)

    @action(detail=True, methods=["post"])
    def hold(self, request, pk=None):
        wo = self.get_object(); wo.status = "hold"; wo.save()
        return Response(WorkOrderDetailSerializer(wo).data)


class ProductionRecordViewSet(viewsets.ModelViewSet):
    serializer_class = ProductionRecordSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["work_order", "machine", "employee", "shift_date"]
    def get_queryset(self): return ProductionRecord.objects.filter(tenant=self.request.tenant).select_related("work_order", "machine")
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class ProductionDowntimeViewSet(viewsets.ModelViewSet):
    serializer_class = ProductionDowntimeSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["machine", "line", "category"]
    def get_queryset(self): return ProductionDowntime.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class QualityCheckViewSet(viewsets.ModelViewSet):
    serializer_class = QualityCheckSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["work_order", "record", "inspector", "result"]
    def get_queryset(self): return QualityCheck.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)
'''

MANUFACTURING_URLS = '''
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"products", views.ProductViewSet)
router.register(r"product-categories", views.ProductCategoryViewSet)
router.register(r"recipes", views.RecipeViewSet)
router.register(r"boms", views.BOMViewSet)
router.register(r"materials", views.MaterialViewSet)
router.register(r"material-batches", views.MaterialBatchViewSet)
router.register(r"work-orders", views.WorkOrderViewSet)
router.register(r"production-records", views.ProductionRecordViewSet)
router.register(r"production-downtime", views.ProductionDowntimeViewSet)
router.register(r"quality-checks", views.QualityCheckViewSet)
urlpatterns = router.urls
'''

MANUFACTURING_ADMIN = '''
from django.contrib import admin
from .models import Product, ProductCategory, Recipe, BOM, Material, MaterialBatch, WorkOrder, ProductionRecord, ProductionDowntime, QualityCheck
admin.site.register(Product); admin.site.register(ProductCategory); admin.site.register(Recipe)
admin.site.register(BOM); admin.site.register(Material); admin.site.register(MaterialBatch)
admin.site.register(WorkOrder); admin.site.register(ProductionRecord); admin.site.register(ProductionDowntime); admin.site.register(QualityCheck)
'''

MANUFACTURING_APPS = '''
from django.apps import AppConfig
class ManufacturingConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"; name = "apps.manufacturing"; verbose_name = "Manufacturing Execution"
'''


# ═══════════════════════════════════════════════
# 6. KPI ENGINE
# ═══════════════════════════════════════════════

KPI_MODELS = '''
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
    class Meta: verbose_name = "KPI"; verbose_name_plural = "KPI\u200cها"; unique_together = [["tenant", "code"]]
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
'''

KPI_SERIALIZERS = '''
from rest_framework import serializers
from .models import KPIDefinition, KPIInstance, KPIHistory, KPITarget


class KPIDefinitionSerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(source="get_category_display", read_only=True)
    class Meta: model = KPIDefinition; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class KPIInstanceSerializer(serializers.ModelSerializer):
    kpi_name = serializers.CharField(source="kpi_definition.name", read_only=True)
    kpi_code = serializers.CharField(source="kpi_definition.code", read_only=True)
    unit = serializers.CharField(source="kpi_definition.unit", read_only=True)
    class Meta: model = KPIInstance; fields = "__all__"; read_only_fields = ["tenant", "calculated_at"]


class KPITargetSerializer(serializers.ModelSerializer):
    class Meta: model = KPITarget; fields = "__all__"; read_only_fields = ["tenant"]
'''

KPI_VIEWS = '''
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Avg, Max, Min
from .models import KPIDefinition, KPIInstance, KPIHistory, KPITarget
from .serializers import KPIDefinitionSerializer, KPIInstanceSerializer, KPITargetSerializer


class KPIDefinitionViewSet(viewsets.ModelViewSet):
    serializer_class = KPIDefinitionSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["category", "is_active", "is_builtin"]; search_fields = ["name", "code"]
    def get_queryset(self): return KPIDefinition.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class KPIInstanceViewSet(viewsets.ModelViewSet):
    serializer_class = KPIInstanceSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["kpi_definition", "entity_type", "entity_id"]
    def get_queryset(self):
        return KPIInstance.objects.filter(tenant=self.request.tenant).select_related("kpi_definition")

    @action(detail=True, methods=["get"])
    def history(self, request, pk=None):
        instance = self.get_object()
        limit = int(request.query_params.get("limit", 100))
        qs = KPIHistory.objects.filter(instance=instance).order_by("-time")[:limit]
        return Response([{"time": h.time.isoformat(), "value": h.value} for h in qs])

    @action(detail=False, methods=["get"])
    def dashboard(self, request):
        tenant = request.tenant
        entity_type = request.query_params.get("entity_type", "production_line")
        entity_id = request.query_params.get("entity_id")
        qs = KPIInstance.objects.filter(tenant=tenant, entity_type=entity_type)
        if entity_id: qs = qs.filter(entity_id=entity_id)
        return Response(KPIInstanceSerializer(qs.select_related("kpi_definition"), many=True).data)


class KPITargetViewSet(viewsets.ModelViewSet):
    serializer_class = KPITargetSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["kpi_definition", "entity_type", "entity_id"]
    def get_queryset(self): return KPITarget.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)
'''

KPI_URLS = '''
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"kpi-definitions", views.KPIDefinitionViewSet)
router.register(r"kpi-instances", views.KPIInstanceViewSet)
router.register(r"kpi-targets", views.KPITargetViewSet)
urlpatterns = router.urls
'''

KPI_ADMIN = '''
from django.contrib import admin
from .models import KPIDefinition, KPIInstance, KPIHistory, KPITarget
admin.site.register(KPIDefinition); admin.site.register(KPIInstance); admin.site.register(KPITarget)
'''

KPI_APPS = '''
from django.apps import AppConfig
class KpiEngineConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"; name = "apps.kpi_engine"; verbose_name = "KPI Engine"
'''


# ═══════════════════════════════════════════════
# 7. ATTENDANCE
# ═══════════════════════════════════════════════

ATTENDANCE_MODELS = '''
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class AttendanceLog(TenantAwareModel):
    METHODS = [("qr", "QR Code"), ("rfid", "RFID"), ("gps", "GPS"), ("face", "Face Recognition"),
               ("manual", _("دستی")), ("kiosk", "Kiosk")]
    employee = models.ForeignKey("personnel.Employee", on_delete=models.CASCADE, related_name="attendance_logs")
    shift_date = models.ForeignKey("shift.ShiftDate", on_delete=models.SET_NULL, null=True, blank=True)
    clock_in = models.DateTimeField(verbose_name=_("ورود"))
    clock_out = models.DateTimeField(null=True, blank=True, verbose_name=_("خروج"))
    method = models.CharField(max_length=20, choices=METHODS, default="manual", verbose_name=_("روش ثبت"))
    lat = models.FloatField(null=True, blank=True); lng = models.FloatField(null=True, blank=True)
    photo_url = models.URLField(blank=True, default="")
    status = models.CharField(max_length=20, choices=[("present", _("حاضر")), ("late", _("تأخیر")),
                              ("early_leave", _("تعجیل")), ("absent", _("غایب"))], default="present")
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: verbose_name = _("ورود/خروج"); verbose_name_plural = _("ورود/خروج"); ordering = ["-clock_in"]


class AttendanceSummary(TenantAwareModel):
    employee = models.ForeignKey("personnel.Employee", on_delete=models.CASCADE, related_name="attendance_summaries")
    date = models.DateField(verbose_name=_("تاریخ"))
    shift_date = models.ForeignKey("shift.ShiftDate", on_delete=models.SET_NULL, null=True, blank=True)
    clock_in = models.DateTimeField(null=True, blank=True); clock_out = models.DateTimeField(null=True, blank=True)
    work_hours = models.FloatField(default=0, verbose_name=_("ساعت کاری"))
    late_minutes = models.IntegerField(default=0, verbose_name=_("تأخیر (دقیقه)"))
    early_leave_minutes = models.IntegerField(default=0, verbose_name=_("تعجیل (دقیقه)"))
    overtime_minutes = models.IntegerField(default=0, verbose_name=_("اضافه کاری (دقیقه)"))
    status = models.CharField(max_length=20, choices=[("present", "حاضر"), ("late", "تأخیر"), ("absent", "غایب"), ("leave", "مرخصی")])
    class Meta: verbose_name = _("خلاصه حضور"); verbose_name_plural = _("خلاصه حضور"); unique_together = [["tenant", "employee", "date"]]
'''

ATTENDANCE_SERIALIZERS = '''
from rest_framework import serializers
from .models import AttendanceLog, AttendanceSummary


class AttendanceLogSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    class Meta: model = AttendanceLog; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class AttendanceSummarySerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    class Meta: model = AttendanceSummary; fields = "__all__"; read_only_fields = ["tenant"]
'''

ATTENDANCE_VIEWS = '''
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.db.models import Sum, Count, Avg
from .models import AttendanceLog, AttendanceSummary
from .serializers import AttendanceLogSerializer, AttendanceSummarySerializer


class AttendanceLogViewSet(viewsets.ModelViewSet):
    serializer_class = AttendanceLogSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["employee", "shift_date", "method", "status", "clock_in"]
    def get_queryset(self): return AttendanceLog.objects.filter(tenant=self.request.tenant).select_related("employee")
    def perform_create(self, s): s.save(tenant=self.request.tenant)

    @action(detail=False, methods=["post"])
    def clock_in(self, request):
        employee_id = request.data.get("employee_id")
        method = request.data.get("method", "manual")
        lat = request.data.get("lat"); lng = request.data.get("lng")
        photo = request.data.get("photo_url", "")
        employee = get_object_or_404(Employee, id=employee_id, tenant=request.tenant)
        log = AttendanceLog.objects.create(tenant=request.tenant, employee=employee,
            clock_in=timezone.now(), method=method, lat=lat, lng=lng, photo_url=photo)
        return Response(AttendanceLogSerializer(log).data, status=201)

    @action(detail=False, methods=["post"])
    def clock_out(self, request):
        employee_id = request.data.get("employee_id")
        log = AttendanceLog.objects.filter(tenant=request.tenant, employee_id=employee_id, clock_out__isnull=True).last()
        if not log: return Response({"error": "No active clock-in found"}, status=400)
        log.clock_out = timezone.now(); log.save()
        return Response(AttendanceLogSerializer(log).data)

    @action(detail=False, methods=["get"])
    def board(self, request):
        tenant = request.tenant; today = timezone.now().date()
        logs = AttendanceLog.objects.filter(tenant=tenant, clock_in__date=today).select_related("employee")
        return Response(AttendanceLogSerializer(logs, many=True).data)


class AttendanceSummaryViewSet(viewsets.ModelViewSet):
    serializer_class = AttendanceSummarySerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["employee", "date", "status"]
    def get_queryset(self): return AttendanceSummary.objects.filter(tenant=self.request.tenant).select_related("employee")
'''

ATTENDANCE_URLS = '''
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"attendance-logs", views.AttendanceLogViewSet)
router.register(r"attendance-summary", views.AttendanceSummaryViewSet)
urlpatterns = router.urls
'''

ATTENDANCE_ADMIN = '''
from django.contrib import admin
from .models import AttendanceLog, AttendanceSummary
admin.site.register(AttendanceLog); admin.site.register(AttendanceSummary)
'''

ATTENDANCE_APPS = '''
from django.apps import AppConfig
class AttendanceConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"; name = "apps.attendance"; verbose_name = "Attendance Engine"
'''


# ═══════════════════════════════════════════════
# 8. TASKS
# ═══════════════════════════════════════════════

TASKS_MODELS = '''
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class TaskDefinition(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام وظیفه"))
    code = models.SlugField(max_length=100, verbose_name=_("کد"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    checklist_template = models.JSONField(default=list, blank=True, verbose_name=_("چک لیست پیش‌فرض"))
    default_priority = models.CharField(max_length=20, choices=[("low", "کم"), ("medium", "متوسط"), ("high", "زیاد"), ("urgent", "فوری")], default="medium")
    default_duration = models.IntegerField(default=60, verbose_name=_("مدت پیش‌فرض (دقیقه)"))
    is_active = models.BooleanField(default=True)
    class Meta: verbose_name = _("تعریف وظیفه"); verbose_name_plural = _("تعاریف وظایف")
    def __str__(self): return self.name


class TaskAssignment(TenantAwareModel):
    STATUS = [("pending", _("در انتظار")), ("in_progress", _("در حال انجام")), ("completed", _("تکمیل")), ("cancelled", _("لغو"))]
    task_definition = models.ForeignKey(TaskDefinition, on_delete=models.CASCADE, related_name="assignments")
    employee = models.ForeignKey("personnel.Employee", on_delete=models.CASCADE, related_name="task_assignments")
    work_order = models.ForeignKey("manufacturing.WorkOrder", on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=500, verbose_name=_("عنوان"))
    description = models.TextField(blank=True, default="")
    priority = models.CharField(max_length=20, choices=[("low", "کم"), ("medium", "متوسط"), ("high", "زیاد"), ("urgent", "فوری")], default="medium")
    status = models.CharField(max_length=20, choices=STATUS, default="pending")
    due_date = models.DateTimeField(null=True, blank=True)
    dependencies = models.JSONField(default=list, blank=True, verbose_name=_("وابستگی‌ها"))
    checklist_data = models.JSONField(default=list, blank=True, verbose_name=_("داده‌های چک لیست"))
    assigned_by = models.ForeignKey("personnel.Employee", on_delete=models.SET_NULL, null=True, blank=True, related_name="tasks_assigned")
    started_at = models.DateTimeField(null=True, blank=True); completed_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: verbose_name = _("اختصاص وظیفه"); verbose_name_plural = _("اختصاص وظایف"); ordering = ["-created_at"]
    def __str__(self): return f"{self.task_definition.name} - {self.employee}"


class TaskChecklist(TenantAwareModel):
    assignment = models.ForeignKey(TaskAssignment, on_delete=models.CASCADE, related_name="checklist")
    item_name = models.CharField(max_length=500, verbose_name=_("نام آیتم"))
    is_required = models.BooleanField(default=True, verbose_name=_("اجباری"))
    is_completed = models.BooleanField(default=False, verbose_name=_("تکمیل شد"))
    completed_at = models.DateTimeField(null=True, blank=True)
    completed_by = models.ForeignKey("personnel.Employee", on_delete=models.SET_NULL, null=True, blank=True)
    class Meta: verbose_name = _("آیتم چک لیست"); verbose_name_plural = _("آیتم‌های چک لیست")
'''

TASKS_SERIALIZERS = '''
from rest_framework import serializers
from .models import TaskDefinition, TaskAssignment, TaskChecklist


class TaskDefinitionSerializer(serializers.ModelSerializer):
    class Meta: model = TaskDefinition; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class TaskChecklistSerializer(serializers.ModelSerializer):
    class Meta: model = TaskChecklist; fields = "__all__"; read_only_fields = ["tenant"]


class TaskAssignmentSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    task_name = serializers.CharField(source="task_definition.name", read_only=True)
    checklist = TaskChecklistSerializer(many=True, read_only=True)
    class Meta: model = TaskAssignment; fields = "__all__"; read_only_fields = ["tenant", "created_at"]
'''

TASKS_VIEWS = '''
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import TaskDefinition, TaskAssignment, TaskChecklist
from .serializers import TaskDefinitionSerializer, TaskAssignmentSerializer, TaskChecklistSerializer


class TaskDefinitionViewSet(viewsets.ModelViewSet):
    serializer_class = TaskDefinitionSerializer; permission_classes = [IsAuthenticated]
    def get_queryset(self): return TaskDefinition.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class TaskAssignmentViewSet(viewsets.ModelViewSet):
    serializer_class = TaskAssignmentSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["employee", "status", "priority", "task_definition", "work_order"]
    def get_queryset(self):
        return TaskAssignment.objects.filter(tenant=self.request.tenant).select_related("employee", "task_definition")

    def perform_create(self, s): s.save(tenant=self.request.tenant)

    @action(detail=True, methods=["post"])
    def start(self, request, pk=None):
        task = self.get_object(); task.status = "in_progress"; task.started_at = timezone.now(); task.save()
        return Response(TaskAssignmentSerializer(task).data)

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        task = self.get_object()
        data = request.data
        task.status = "completed"; task.completed_at = timezone.now()
        task.notes = data.get("notes", ""); task.save()
        if data.get("checklist"):
            for item in data["checklist"]:
                TaskChecklist.objects.create(tenant=request.tenant, assignment=task, **item)
        return Response(TaskAssignmentSerializer(task).data)

    @action(detail=False, methods=["get"])
    def my_tasks(self, request):
        user = request.user
        try:
            emp = user.employee
            qs = TaskAssignment.objects.filter(tenant=request.tenant, employee=emp).exclude(status="completed")
            return Response(TaskAssignmentSerializer(qs, many=True).data)
        except: return Response([])
'''

TASKS_URLS = '''
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"task-definitions", views.TaskDefinitionViewSet)
router.register(r"task-assignments", views.TaskAssignmentViewSet)
urlpatterns = router.urls
'''

TASKS_ADMIN = '''
from django.contrib import admin
from .models import TaskDefinition, TaskAssignment, TaskChecklist
admin.site.register(TaskDefinition); admin.site.register(TaskAssignment); admin.site.register(TaskChecklist)
'''

TASKS_APPS = '''
from django.apps import AppConfig
class TasksConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"; name = "apps.tasks"; verbose_name = "Task Management"
'''


# ═══════════════════════════════════════════════
# 9. RULES — Rule Engine
# ═══════════════════════════════════════════════

RULES_MODELS = '''
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class RuleDefinition(TenantAwareModel):
    TRIGGERS = [("attendance.late", _("تأخیر")), ("attendance.absent", _("غیبت")),
                ("attendance.early_leave", _("تعجیل")), ("attendance.overtime", _("اضافه کاری")),
                ("production.start", _("شروع تولید")), ("production.end", _("پایان تولید")),
                ("quality.fail", _("عدم کیفیت")), ("machine.down", _("خرابی دستگاه")),
                ("machine.maintenance_due", _("نگهداری")), ("scoring.threshold", _("آستانه امتیاز")),
                ("task.overdue", _("تأخیر وظیفه")), ("checklist.incomplete", _("چک لیست ناقص")),
                ("shift.swap_request", _("تعویض شیفت")), ("kpi.below_target", _("زیر هدف KPI")),
                ("kpi.above_target", _("بالای هدف KPI")), ("cron.schedule", _("زمانبندی")),
                ("custom", _("سفارشی"))]

    name = models.CharField(max_length=255, verbose_name=_("نام قانون"))
    code = models.SlugField(max_length=100, verbose_name=_("کد"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    trigger_event = models.CharField(max_length=50, choices=TRIGGERS, verbose_name=_("رویداد"))
    conditions = models.JSONField(default=dict, verbose_name=_("شرایط (JSON AST)"))
    actions = models.JSONField(default=list, verbose_name=_("اقدامات"))
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))
    priority = models.IntegerField(default=0, verbose_name=_("اولویت"))
    version = models.IntegerField(default=1, verbose_name=_("نسخه"))
    created_by = models.ForeignKey("personnel.Employee", on_delete=models.SET_NULL, null=True, blank=True)
    updated_by = models.ForeignKey("personnel.Employee", on_delete=models.SET_NULL, null=True, blank=True, related_name="rules_updated")
    execution_count = models.IntegerField(default=0)
    last_executed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = _("قانون"); verbose_name_plural = _("قوانین"); ordering = ["-priority", "name"]
        unique_together = [["tenant", "code"]]

    def __str__(self): return self.name


class RuleExecutionLog(TenantAwareModel):
    rule = models.ForeignKey(RuleDefinition, on_delete=models.CASCADE, related_name="execution_logs")
    trigger_event = models.CharField(max_length=50)
    entity_type = models.CharField(max_length=50, blank=True, default="")
    entity_id = models.UUIDField(null=True, blank=True)
    matched = models.BooleanField(default=False)
    actions_taken = models.JSONField(default=list, blank=True)
    error_message = models.TextField(blank=True, default="")
    executed_at = models.DateTimeField(auto_now_add=True)
    execution_time_ms = models.IntegerField(default=0)

    class Meta:
        verbose_name = _("لاگ اجرای قانون"); verbose_name_plural = _("لاگ‌های اجرای قانون"); ordering = ["-executed_at"]
'''

RULES_SERIALIZERS = '''
from rest_framework import serializers
from .models import RuleDefinition, RuleExecutionLog


class RuleDefinitionSerializer(serializers.ModelSerializer):
    class Meta: model = RuleDefinition; fields = "__all__"; read_only_fields = ["tenant", "version", "execution_count", "last_executed_at", "created_at"]


class RuleExecutionLogSerializer(serializers.ModelSerializer):
    rule_name = serializers.CharField(source="rule.name", read_only=True)
    class Meta: model = RuleExecutionLog; fields = "__all__"; read_only_fields = ["tenant", "executed_at"]
'''

RULES_VIEWS = '''
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import RuleDefinition, RuleExecutionLog
from .serializers import RuleDefinitionSerializer, RuleExecutionLogSerializer


class RuleDefinitionViewSet(viewsets.ModelViewSet):
    serializer_class = RuleDefinitionSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["trigger_event", "is_active"]; search_fields = ["name", "code"]
    def get_queryset(self): return RuleDefinition.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant, created_by=self.request.user.employee if hasattr(self.request.user, 'employee') else None)

    @action(detail=True, methods=["post"])
    def toggle(self, request, pk=None):
        rule = self.get_object(); rule.is_active = not rule.is_active; rule.save()
        return Response({"is_active": rule.is_active})

    @action(detail=True, methods=["post"])
    def test(self, request, pk=None):
        rule = self.get_object()
        test_data = request.data
        from .services.rule_engine import evaluate_rule
        result = evaluate_rule(rule, test_data)
        return Response(result)


class RuleExecutionLogViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RuleExecutionLogSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["rule", "trigger_event", "matched"]
    def get_queryset(self): return RuleExecutionLog.objects.filter(tenant=self.request.tenant).select_related("rule")
'''

RULES_URLS = '''
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"rule-definitions", views.RuleDefinitionViewSet)
router.register(r"rule-execution-logs", views.RuleExecutionLogViewSet)
urlpatterns = router.urls
'''

RULES_ADMIN = '''
from django.contrib import admin
from .models import RuleDefinition, RuleExecutionLog
admin.site.register(RuleDefinition); admin.site.register(RuleExecutionLog)
'''

RULES_APPS = '''
from django.apps import AppConfig
class RulesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"; name = "apps.rules"; verbose_name = "Rule Engine"
'''


# ═══════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════

ALL_APPS = [
    ("factory", FACTORY_MODELS, FACTORY_SERIALIZERS, FACTORY_VIEWS, FACTORY_URLS, FACTORY_ADMIN, FACTORY_APPS),
    ("personnel", PERSONNEL_MODELS, PERSONNEL_SERIALIZERS, PERSONNEL_VIEWS, PERSONNEL_URLS, PERSONNEL_ADMIN, PERSONNEL_APPS),
    ("shift", SHIFT_MODELS, SHIFT_SERIALIZERS, SHIFT_VIEWS, SHIFT_URLS, SHIFT_ADMIN, SHIFT_APPS),
    ("production", PRODUCTION_MODELS, PRODUCTION_SERIALIZERS, PRODUCTION_VIEWS, PRODUCTION_URLS, PRODUCTION_ADMIN, PRODUCTION_APPS),
    ("manufacturing", MANUFACTURING_MODELS, MANUFACTURING_SERIALIZERS, MANUFACTURING_VIEWS, MANUFACTURING_URLS, MANUFACTURING_ADMIN, MANUFACTURING_APPS),
    ("kpi_engine", KPI_MODELS, KPI_SERIALIZERS, KPI_VIEWS, KPI_URLS, KPI_ADMIN, KPI_APPS),
    ("attendance", ATTENDANCE_MODELS, ATTENDANCE_SERIALIZERS, ATTENDANCE_VIEWS, ATTENDANCE_URLS, ATTENDANCE_ADMIN, ATTENDANCE_APPS),
    ("tasks", TASKS_MODELS, TASKS_SERIALIZERS, TASKS_VIEWS, TASKS_URLS, TASKS_ADMIN, TASKS_APPS),
    ("rules", RULES_MODELS, RULES_SERIALIZERS, RULES_VIEWS, RULES_URLS, RULES_ADMIN, RULES_APPS),
]


def main():
    print("FactoryOS Phase 4 — Backend Generator")
    print("=" * 50)
    for name, models, serializers, views, urls, admin, apps_cfg in ALL_APPS:
        print(f"\\n--- {name.upper()} ---")
        make_app(name, models, serializers, views, urls, admin, apps_cfg)
    print("\\n" + "=" * 50)
    print(f"OK All {len(ALL_APPS)} Phase 4 apps generated!")
    print("Next: Update settings + urls + validate")


if __name__ == "__main__":
    main()
