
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
