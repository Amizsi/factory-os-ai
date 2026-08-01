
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
