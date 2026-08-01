import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class WorkflowStatus(models.TextChoices):
    ACTIVE = "active", _("فعال")
    INACTIVE = "inactive", _("غیرفعال")
    ARCHIVED = "archived", _("بایگانی شده")


class StepType(models.TextChoices):
    APPROVAL = "approval", _("تأیید")
    REVIEW = "review", _("بازبینی")
    TASK = "task", _("وظیفه")
    NOTIFICATION = "notification", _("اعلان")
    CONDITION = "condition", _("شرط")
    SUB_WORKFLOW = "sub_workflow", _("زیر گردش کار")
    WAIT = "wait", _("انتظار")
    WEBHOOK = "webhook", "Webhook"


class WorkflowDefinition(TenantAwareModel):
    """Workflow template/definition."""
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    code = models.SlugField(max_length=100, verbose_name=_("کد"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    version = models.IntegerField(default=1, verbose_name=_("نسخه"))
    status = models.CharField(max_length=20, choices=WorkflowStatus.choices, default=WorkflowStatus.ACTIVE, verbose_name=_("وضعیت"))

    # Graphical workflow stored as JSON
    # nodes: [{id, type, label, config}]
    # edges: [{id, from, to, label, condition}]
    graph_data = models.JSONField(default=dict, blank=True, verbose_name=_("داده‌های گراف"))
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات"))

    # Timeout
    timeout_hours = models.IntegerField(default=48, verbose_name=_("مهلت (ساعت)"))
    notify_on_timeout = models.BooleanField(default=True, verbose_name=_("اعلان در زمان مهلت"))

    # Triggers
    trigger_type = models.CharField(max_length=50, blank=True, default="", verbose_name=_("نوع محرک"))
    trigger_config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات محرک"))

    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="workflows_created", verbose_name=_("ایجاد کننده"))
    updated_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="workflows_updated", verbose_name=_("به‌روزرسانی کننده"))

    class Meta:
        verbose_name = _("تعریف گردش کار")
        verbose_name_plural = _("تعاریف گردش کار")
        ordering = ["name"]
        unique_together = [["tenant", "code"]]

    def __str__(self):
        return f"{self.name} (v{self.version})"


class WorkflowStep(TenantAwareModel):
    """Individual step within a workflow."""
    workflow = models.ForeignKey(WorkflowDefinition, on_delete=models.CASCADE, related_name="steps", verbose_name=_("گردش کار"))
    step_id = models.CharField(max_length=100, verbose_name=_("شناسه مرحله"))
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    step_type = models.CharField(max_length=30, choices=StepType.choices, default=StepType.APPROVAL, verbose_name=_("نوع"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))

    # Assignment
    assignee_type = models.CharField(max_length=20, choices=[
        ("role", "نقش"), ("user", "کاربر"), ("manager", "مدیر"),
        ("supervisor", "سرپرست"), ("form_field", "فیلد فرم"),
    ], default="role", verbose_name=_("نوع مسئول"))
    assignee_role = models.CharField(max_length=100, blank=True, default="", verbose_name=_("نقش مسئول"))
    assignee_user = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="workflow_step_assignments", verbose_name=_("کاربر مسئول"))

    # Configuration
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات"))
    timeout_hours = models.IntegerField(default=24, verbose_name=_("مهلت (ساعت)"))
    is_mandatory = models.BooleanField(default=True, verbose_name=_("اجباری"))
    sort_order = models.IntegerField(default=0, verbose_name=_("ترتیب"))

    # Notifications
    notify_on_assign = models.BooleanField(default=True, verbose_name=_("اعلان در زمان اختصاص"))
    notify_on_complete = models.BooleanField(default=True, verbose_name=_("اعلان در زمان تکمیل"))
    notify_channels = models.JSONField(default=list, blank=True, verbose_name=_("کانال‌های اعلان"))

    class Meta:
        verbose_name = _("مرحله گردش کار")
        verbose_name_plural = _("مراحل گردش کار")
        ordering = ["workflow", "sort_order"]
        unique_together = [["workflow", "step_id"]]

    def __str__(self):
        return f"{self.workflow.name} → {self.name}"


class WorkflowInstance(TenantAwareModel):
    """A running instance of a workflow."""
    workflow = models.ForeignKey(WorkflowDefinition, on_delete=models.CASCADE, related_name="instances", verbose_name=_("گردش کار"))
    title = models.CharField(max_length=500, verbose_name=_("عنوان"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))

    # Status
    status = models.CharField(max_length=20, choices=[
        ("pending", "در انتظار"), ("active", "فعال"), ("completed", "تکمیل شده"),
        ("rejected", "رد شده"), ("cancelled", "لغو شده"), ("timed_out", "منقضی شده"),
    ], default="pending", verbose_name=_("وضعیت"))
    current_step = models.CharField(max_length=100, blank=True, default="", verbose_name=_("مرحله فعلی"))

    # Related object (polymorphic)
    related_object_type = models.CharField(max_length=100, blank=True, default="", verbose_name=_("نوع شیء مرتبط"))
    related_object_id = models.UUIDField(null=True, blank=True, verbose_name=_("شناسه شیء مرتبط"))

    # Form data
    form_data = models.JSONField(default=dict, blank=True, verbose_name=_("داده‌های فرم"))

    # Assignment
    assigned_to = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="workflow_instances_assigned", verbose_name=_("اختصاص داده شده به"))
    assigned_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ اختصاص"))

    # Timing
    started_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ شروع"))
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ تکمیل"))
    deadline = models.DateTimeField(null=True, blank=True, verbose_name=_("مهلت"))
    timed_out_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ انقضا"))

    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="workflow_instances_created", verbose_name=_("ایجاد کننده"))

    class Meta:
        verbose_name = _("نمونه گردش کار")
        verbose_name_plural = _("نمونه‌های گردش کار")
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["workflow", "status"]),
            models.Index(fields=["assigned_to", "status"]),
        ]

    def __str__(self):
        return f"{self.workflow.name} - {self.title[:40]}"


class WorkflowApproval(TenantAwareModel):
    """Approval/rejection record for a workflow step."""
    instance = models.ForeignKey(WorkflowInstance, on_delete=models.CASCADE, related_name="approvals", verbose_name=_("نمونه"))
    step_id = models.CharField(max_length=100, verbose_name=_("شناسه مرحله"))
    step_name = models.CharField(max_length=255, verbose_name=_("نام مرحله"))
    decision = models.CharField(max_length=20, choices=[
        ("approved", "تأیید"), ("rejected", "رد"), ("delegated", "ارجاع"),
        ("skipped", "رد شدن"), ("info", "اطلاع"),
    ], verbose_name=_("تصمیم"))
    comment = models.TextField(blank=True, default="", verbose_name=_("نظر"))
    user = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, verbose_name=_("کاربر"))
    delegated_to = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="workflow_delegations", verbose_name=_("ارجاع به"))
    metadata = models.JSONField(default=dict, blank=True, verbose_name=_("اطلاعات اضافی"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ"))

    class Meta:
        verbose_name = _("تأیید گردش کار")
        verbose_name_plural = _("تأییدهای گردش کار")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.instance.title} → {self.get_decision_display()}"


class WorkflowAssignment(TenantAwareModel):
    """User assignment for a workflow task."""
    instance = models.ForeignKey(WorkflowInstance, on_delete=models.CASCADE, related_name="assignments", verbose_name=_("نمونه"))
    step_id = models.CharField(max_length=100, verbose_name=_("شناسه مرحله"))
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, verbose_name=_("کاربر"))
    status = models.CharField(max_length=20, choices=[
        ("pending", "در انتظار"), ("in_progress", "در حال انجام"),
        ("completed", "تکمیل شده"), ("delegated", "ارجاع شده"),
    ], default="pending", verbose_name=_("وضعیت"))
    notified_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ اعلان"))
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ تکمیل"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ ایجاد"))

    class Meta:
        verbose_name = _("اختصاص گردش کار")
        verbose_name_plural = _("اختصاصات گردش کار")
        unique_together = [["instance", "step_id", "user"]]
