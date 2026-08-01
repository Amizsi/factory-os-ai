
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
