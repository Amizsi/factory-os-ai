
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
