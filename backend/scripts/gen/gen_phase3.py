# FactoryOS Phase 3 Generator
# Alarms, Incidents, Workflows, Notify, CAPA

import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))

APPS_DIR = os.path.join(BASE, "apps")


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")
    print(f"  -> {os.path.relpath(path, BASE)}")


# ============================================================
# 1. ALARMS
# ============================================================
ALARMS_MODELS = r'''
import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.core.models import TenantAwareModel


class RuleSeverity(models.TextChoices):
    DISASTER = "disaster", _("فاجعه")
    CRITICAL = "critical", _("بحرانی")
    HIGH = "high", _("بالا")
    MEDIUM = "medium", _("متوسط")
    LOW = "low", _("کم")
    INFO = "info", _("اطلاعاتی")


class RuleCategory(models.TextChoices):
    THRESHOLD = "threshold", _("آستانه")
    RATE_OF_CHANGE = "rate_of_change", _("نرخ تغییر")
    TREND = "trend", _("روند")
    DEVIATION = "deviation", _("انحراف")
    PREDICTION = "prediction", _("پیش‌بینی")
    ANOMALY = "anomaly", _("ناهنجاری")
    DISCONNECTED = "disconnected", _("قطع ارتباط")
    NO_DATA = "no_data", _("بدون داده")
    FORMULA = "formula", _("فرمول")
    SYSTEM = "system", _("سیستمی")
    SECURITY = "security", _("امنیتی")
    CUSTOM = "custom", _("سفارشی")


class RuleSource(models.TextChoices):
    PLC = "plc", "PLC"
    MQTT = "mqtt", "MQTT"
    TAG = "tag", "Tag"
    SENSOR = "sensor", "Sensor"
    MACHINE = "machine", "Machine"
    FORM = "form", "Form"
    CHART = "chart", "Chart"
    FORMULA = "formula", "Formula"
    API = "api", "API"
    WEBHOOK = "webhook", "Webhook"
    SYSTEM = "system", "System"
    SECURITY = "security", "Security"


class AlarmStatus(models.TextChoices):
    ACTIVE = "active", _("فعال")
    ACKNOWLEDGED = "acknowledged", _("تأیید شده")
    RESOLVED = "resolved", _("رفع شده")
    SHELVED = "shelved", _("به تعویق افتاده")
    ESCALATED = "escalated", _("سطح بالاتر")
    DISABLED = "disabled", _("غیرفعال")


class AlarmRule(TenantAwareModel):
    """A configurable alarm rule with conditions stored as JSON AST."""
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    code = models.SlugField(max_length=100, verbose_name=_("کد"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    category = models.CharField(max_length=30, choices=RuleCategory.choices, default=RuleCategory.THRESHOLD, verbose_name=_("دسته"))
    source = models.CharField(max_length=30, choices=RuleSource.choices, default=RuleSource.TAG, verbose_name=_("منبع"))
    source_id = models.CharField(max_length=255, blank=True, default="", verbose_name=_("شناسه منبع"))
    severity = models.CharField(max_length=20, choices=RuleSeverity.choices, default=RuleSeverity.MEDIUM, verbose_name=_("شدت"))
    priority = models.IntegerField(default=5, validators=[MinValueValidator(1), MaxValueValidator(10)], verbose_name=_("اولویت"))

    # Rule conditions stored as JSON AST
    # Format: {"operator": "AND", "conditions": [{"field": "value", "operator": ">", "value": 100}, ...]}
    # Nested groups supported: {"operator": "OR", "conditions": [{"group": {...}}, {"condition": {...}}]}
    conditions = models.JSONField(default=dict, verbose_name=_("شرایط (JSON AST)"))
    logic = models.TextField(blank=True, default="", verbose_name=_("منطق به صورت متن"))

    # Actions
    actions = models.JSONField(default=list, blank=True, verbose_name=_("اقدامات"))
    notify_roles = models.JSONField(default=list, blank=True, verbose_name=_("نقش‌های مطلع"))
    notify_users = models.JSONField(default=list, blank=True, verbose_name=_("کاربران مطلع"))
    lock_screen = models.BooleanField(default=False, verbose_name=_("قفل صفحه"))
    lock_module = models.CharField(max_length=100, blank=True, default="", verbose_name=_("قفل ماژول"))
    required_actions = models.JSONField(default=list, blank=True, verbose_name=_("اقدامات اجباری"))

    # Scheduling
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))
    is_template = models.BooleanField(default=False, verbose_name=_("الگو"))
    auto_resolve = models.BooleanField(default=True, verbose_name=_("رفع خودکار"))
    auto_resolve_seconds = models.IntegerField(default=300, verbose_name=_("زمان رفع خودکار (ثانیه)"))
    cooldown_seconds = models.IntegerField(default=60, verbose_name=_("فاصله بین هشدارها (ثانیه)"))
    debounce_seconds = models.IntegerField(default=0, verbose_name=_("تأخیر (Debounce) (ثانیه)"))

    # Effective period
    effective_start = models.TimeField(null=True, blank=True, verbose_name=_("شروع زمان مؤثر"))
    effective_end = models.TimeField(null=True, blank=True, verbose_name=_("پایان زمان مؤثر"))
    effective_days = models.JSONField(default=list, blank=True, verbose_name=_("روزهای مؤثر"))

    # Metadata
    version = models.IntegerField(default=1, verbose_name=_("نسخه"))
    last_triggered_at = models.DateTimeField(null=True, blank=True, verbose_name=_("آخرین فعال‌سازی"))
    trigger_count = models.IntegerField(default=0, verbose_name=_("تعداد فعال‌سازی"))
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="alarm_rules_created", verbose_name=_("ایجاد کننده"))
    updated_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="alarm_rules_updated", verbose_name=_("به‌روزرسانی کننده"))

    class Meta:
        verbose_name = _("قانون هشدار")
        verbose_name_plural = _("قوانین هشدار")
        ordering = ["-priority", "name"]
        unique_together = [["tenant", "code"]]
        indexes = [
            models.Index(fields=["tenant", "is_active"]),
            models.Index(fields=["severity", "is_active"]),
            models.Index(fields=["source", "source_id"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.get_severity_display()})"


class AlarmEvent(TenantAwareModel):
    """An actual alarm event firing."""
    rule = models.ForeignKey(AlarmRule, on_delete=models.CASCADE, related_name="events", verbose_name=_("قانون"))
    source = models.CharField(max_length=30, choices=RuleSource.choices, verbose_name=_("منبع"))
    source_id = models.CharField(max_length=255, blank=True, default="", verbose_name=_("شناسه منبع"))
    source_name = models.CharField(max_length=255, blank=True, default="", verbose_name=_("نام منبع"))
    severity = models.CharField(max_length=20, choices=RuleSeverity.choices, verbose_name=_("شدت"))
    priority = models.IntegerField(verbose_name=_("اولویت"))

    message = models.TextField(verbose_name=_("پیام"))
    details = models.JSONField(default=dict, blank=True, verbose_name=_("جزئیات"))
    current_value = models.CharField(max_length=255, blank=True, default="", verbose_name=_("مقدار فعلی"))
    threshold_value = models.CharField(max_length=255, blank=True, default="", verbose_name=_("مقدار آستانه"))
    unit = models.CharField(max_length=50, blank=True, default="", verbose_name=_("واحد"))

    status = models.CharField(max_length=20, choices=AlarmStatus.choices, default=AlarmStatus.ACTIVE, verbose_name=_("وضعیت"))
    acknowledged_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="alarm_events_acknowledged", verbose_name=_("تأیید شده توسط"))
    acknowledged_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ تأیید"))
    resolved_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="alarm_events_resolved", verbose_name=_("رفع شده توسط"))
    resolved_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ رفع"))
    resolved_note = models.TextField(blank=True, default="", verbose_name=_("یادداشت رفع"))
    escalated_to = models.CharField(max_length=255, blank=True, default="", verbose_name=_("سطح بالاتر ارسال به"))
    escalated_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ سطح بالاتر"))
    duration_seconds = models.IntegerField(null=True, blank=True, verbose_name=_("مدت (ثانیه)"))

    # For lock screen flow
    lock_screen_id = models.CharField(max_length=100, blank=True, default="", verbose_name=_("شناسه قفل صفحه"))
    lock_screen_resolved = models.BooleanField(default=False, verbose_name=_("قفل صفحه رفع شد"))
    lock_screen_resolved_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ رفع قفل"))

    fired_at = models.DateTimeField(auto_now_add=True, db_index=True, verbose_name=_("زمان فعال‌سازی"))

    class Meta:
        verbose_name = _("رویداد هشدار")
        verbose_name_plural = _("رویدادهای هشدار")
        ordering = ["-fired_at"]
        indexes = [
            models.Index(fields=["rule", "status"]),
            models.Index(fields=["severity", "status"]),
            models.Index(fields=["source", "source_id", "status"]),
            models.Index(fields=["tenant", "fired_at"]),
        ]

    def __str__(self):
        return f"[{self.get_severity_display()}] {self.message[:60]}"


class AlarmEscalation(TenantAwareModel):
    """Escalation levels for alarm rules."""
    rule = models.ForeignKey(AlarmRule, on_delete=models.CASCADE, related_name="escalations", verbose_name=_("قانون"))
    level = models.IntegerField(verbose_name=_("سطح"))
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    timeout_seconds = models.IntegerField(default=300, verbose_name=_("مهلت (ثانیه)"))
    notify_roles = models.JSONField(default=list, blank=True, verbose_name=_("نقش‌ها"))
    notify_users = models.JSONField(default=list, blank=True, verbose_name=_("کاربران"))
    notify_channels = models.JSONField(default=list, blank=True, verbose_name=_("کانال‌های اعلان"))
    actions = models.JSONField(default=list, blank=True, verbose_name=_("اقدامات"))
    lock_screen = models.BooleanField(default=False, verbose_name=_("قفل صفحه"))
    lock_module = models.CharField(max_length=100, blank=True, default="", verbose_name=_("قفل ماژول"))
    required_actions = models.JSONField(default=list, blank=True, verbose_name=_("اقدامات اجباری"))
    sort_order = models.IntegerField(default=0, verbose_name=_("ترتیب"))

    class Meta:
        verbose_name = _("سطح بالاتر هشدار")
        verbose_name_plural = _("سطوح بالاتر هشدار")
        ordering = ["rule", "level"]
        unique_together = [["rule", "level"]]

    def __str__(self):
        return f"{self.rule.name} → سطح {self.level}: {self.name}"


class AlarmShelve(TenantAwareModel):
    """Temporary shelving of alarms."""
    rule = models.ForeignKey(AlarmRule, on_delete=models.CASCADE, related_name="shelves", verbose_name=_("قانون"))
    shelved_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, verbose_name=_("به تعویق انداخته توسط"))
    reason = models.TextField(verbose_name=_("دلیل"))
    expires_at = models.DateTimeField(null=True, blank=True, verbose_name=_("انقضا"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ"))
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))

    class Meta:
        verbose_name = _("تعویق هشدار")
        verbose_name_plural = _("تعویق هشدارها")

    def __str__(self):
        return f"{self.rule.name} → {self.reason[:50]}"


class LockScreenSession(TenantAwareModel):
    """Lock screen sessions triggered by alarms."""
    alarm_event = models.ForeignKey(AlarmEvent, on_delete=models.CASCADE, related_name="lock_screens", verbose_name=_("رویداد هشدار"))
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="lock_screen_sessions", verbose_name=_("کاربر"))
    module = models.CharField(max_length=100, blank=True, default="", verbose_name=_("ماژول"))
    scope = models.CharField(max_length=20, choices=[("page", "صفحه"), ("module", "ماژول"), ("system", "سیستم")], default="page", verbose_name=_("محدوده"))
    is_resolved = models.BooleanField(default=False, verbose_name=_("رفع شد"))
    photo_required = models.BooleanField(default=False, verbose_name=_("عکس اجباری"))
    photo_url = models.URLField(blank=True, default="", verbose_name=_("آدرس عکس"))
    signature_required = models.BooleanField(default=False, verbose_name=_("امضا اجباری"))
    signature_url = models.URLField(blank=True, default="", verbose_name=_("آدرس امضا"))
    supervisor_required = models.BooleanField(default=False, verbose_name=_("تأیید سرپرست اجباری"))
    supervisor = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="lock_screen_approvals", verbose_name=_("سرپرست"))
    supervisor_approved_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ تأیید سرپرست"))
    qr_required = models.BooleanField(default=False, verbose_name=_("QR کد اجباری"))
    qr_scanned = models.BooleanField(default=False, verbose_name=_("QR اسکن شد"))
    note = models.TextField(blank=True, default="", verbose_name=_("یادداشت"))
    resolved_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ رفع"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ ایجاد"))

    class Meta:
        verbose_name = _("جلسه قفل صفحه")
        verbose_name_plural = _("جلسات قفل صفحه")
        ordering = ["-created_at"]

    def __str__(self):
        return f"Lock {self.scope}: {self.user} - {self.module or 'System'}"
'''


ALARMS_SERIALIZERS = r'''
from rest_framework import serializers
from .models import AlarmRule, AlarmEvent, AlarmEscalation, AlarmShelve, LockScreenSession


class AlarmRuleSerializer(serializers.ModelSerializer):
    severity_display = serializers.CharField(source="get_severity_display", read_only=True)
    category_display = serializers.CharField(source="get_category_display", read_only=True)
    source_display = serializers.CharField(source="get_source_display", read_only=True)

    class Meta:
        model = AlarmRule
        fields = "__all__"
        read_only_fields = ["tenant", "version", "last_triggered_at", "trigger_count", "created_at", "updated_at"]


class AlarmRuleListSerializer(serializers.ModelSerializer):
    severity_display = serializers.CharField(source="get_severity_display", read_only=True)
    event_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = AlarmRule
        fields = ["id", "name", "code", "severity", "severity_display", "category", "source", "is_active",
                  "last_triggered_at", "trigger_count", "event_count", "priority", "created_at"]


class AlarmEventSerializer(serializers.ModelSerializer):
    rule_name = serializers.CharField(source="rule.name", read_only=True)
    severity_display = serializers.CharField(source="get_severity_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = AlarmEvent
        fields = "__all__"
        read_only_fields = ["tenant", "fired_at", "duration_seconds"]


class AlarmEventAcknowledgeSerializer(serializers.Serializer):
    note = serializers.CharField(required=False, allow_blank=True)


class AlarmEventResolveSerializer(serializers.Serializer):
    note = serializers.CharField(required=False, allow_blank=True)


class AlarmEscalationSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlarmEscalation
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]


class AlarmShelveSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlarmShelve
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]


class LockScreenSessionSerializer(serializers.ModelSerializer):
    alarm_event_message = serializers.CharField(source="alarm_event.message", read_only=True)

    class Meta:
        model = LockScreenSession
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]


class LockScreenResolveSerializer(serializers.Serializer):
    photo_url = serializers.URLField(required=False, allow_blank=True)
    signature_url = serializers.URLField(required=False, allow_blank=True)
    supervisor_id = serializers.UUIDField(required=False)
    qr_scanned = serializers.BooleanField(required=False)
    note = serializers.CharField(required=False, allow_blank=True)
'''


ALARMS_VIEWS = r'''
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count, Q
from django.utils import timezone
from .models import AlarmRule, AlarmEvent, AlarmEscalation, AlarmShelve, LockScreenSession
from .serializers import (
    AlarmRuleSerializer, AlarmRuleListSerializer,
    AlarmEventSerializer, AlarmEventAcknowledgeSerializer, AlarmEventResolveSerializer,
    AlarmEscalationSerializer, AlarmShelveSerializer,
    LockScreenSessionSerializer, LockScreenResolveSerializer,
)


class AlarmRuleViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filterset_fields = ["severity", "category", "source", "is_active", "is_template"]
    search_fields = ["name", "code", "description"]

    def get_serializer_class(self):
        if self.action == "list":
            return AlarmRuleListSerializer
        return AlarmRuleSerializer

    def get_queryset(self):
        return AlarmRule.objects.filter(tenant=self.request.tenant).annotate(
            event_count=Count("events", filter=Q(events__status="active"))
        )

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    def perform_update(self, serializer):
        serializer.save(updated_by=self.request.user)

    @action(detail=True, methods=["post"])
    def toggle(self, request, pk=None):
        rule = self.get_object()
        rule.is_active = not rule.is_active
        rule.save(update_fields=["is_active"])
        return Response({"is_active": rule.is_active})

    @action(detail=False, methods=["get"])
    def dashboard(self, request):
        tenant = request.tenant
        total_rules = AlarmRule.objects.filter(tenant=tenant).count()
        active_rules = AlarmRule.objects.filter(tenant=tenant, is_active=True).count()
        total_events = AlarmEvent.objects.filter(tenant=tenant).count()
        active_events = AlarmEvent.objects.filter(tenant=tenant, status="active").count()
        by_severity = (
            AlarmEvent.objects.filter(tenant=tenant)
            .values("severity")
            .annotate(count=Count("id"))
        )
        return Response({
            "total_rules": total_rules,
            "active_rules": active_rules,
            "total_events": total_events,
            "active_events": active_events,
            "by_severity": by_severity,
        })


class AlarmEventViewSet(viewsets.ModelViewSet):
    serializer_class = AlarmEventSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["rule", "severity", "status", "source"]
    search_fields = ["message", "source_name"]

    def get_queryset(self):
        return AlarmEvent.objects.filter(tenant=self.request.tenant).select_related("rule")

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)

    @action(detail=True, methods=["post"])
    def acknowledge(self, request, pk=None):
        event = self.get_object()
        if event.status not in ("active",):
            return Response({"error": "فقط رویدادهای فعال قابل تأیید هستند"}, status=400)
        event.status = "acknowledged"
        event.acknowledged_by = request.user
        event.acknowledged_at = timezone.now()
        event.save()
        return Response(AlarmEventSerializer(event).data)

    @action(detail=True, methods=["post"])
    def resolve(self, request, pk=None):
        event = self.get_object()
        if event.status in ("resolved", "disabled"):
            return Response({"error": "رویداد قبلاً رفع شده"}, status=400)
        serializer = AlarmEventResolveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        event.status = "resolved"
        event.resolved_by = request.user
        event.resolved_at = timezone.now()
        event.resolved_note = serializer.validated_data.get("note", "")
        if event.fired_at:
            event.duration_seconds = int((timezone.now() - event.fired_at).total_seconds())
        event.save()
        return Response(AlarmEventSerializer(event).data)

    @action(detail=True, methods=["post"])
    def shelve(self, request, pk=None):
        event = self.get_object()
        expires_in = request.data.get("expires_in_minutes", 60)
        event.status = "shelved"
        event.save()
        AlarmShelve.objects.create(
            tenant=request.tenant,
            rule=event.rule,
            shelved_by=request.user,
            reason=request.data.get("reason", ""),
            expires_at=timezone.now() + timezone.timedelta(minutes=int(expires_in)),
        )
        return Response(AlarmEventSerializer(event).data)

    @action(detail=False, methods=["get"])
    def timeline(self, request):
        limit = int(request.query_params.get("limit", 50))
        events = self.get_queryset().order_by("-fired_at")[:limit]
        return Response(AlarmEventSerializer(events, many=True).data)

    @action(detail=False, methods=["get"])
    def stats(self, request):
        tenant = request.tenant
        today = timezone.now().date()
        return Response({
            "active": AlarmEvent.objects.filter(tenant=tenant, status="active").count(),
            "acknowledged": AlarmEvent.objects.filter(tenant=tenant, status="acknowledged").count(),
            "resolved_today": AlarmEvent.objects.filter(
                tenant=tenant, status="resolved", resolved_at__date=today
            ).count(),
            "total_today": AlarmEvent.objects.filter(tenant=tenant, fired_at__date=today).count(),
        })


class AlarmEscalationViewSet(viewsets.ModelViewSet):
    serializer_class = AlarmEscalationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return AlarmEscalation.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class AlarmShelveViewSet(viewsets.ModelViewSet):
    serializer_class = AlarmShelveSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return AlarmShelve.objects.filter(tenant=self.request.tenant, is_active=True)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class LockScreenSessionViewSet(viewsets.ModelViewSet):
    serializer_class = LockScreenSessionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return LockScreenSession.objects.filter(tenant=self.request.tenant, user=self.request.user)

    @action(detail=True, methods=["post"])
    def resolve_lock(self, request, pk=None):
        session = self.get_object()
        serializer = LockScreenResolveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        if data.get("photo_url"):
            session.photo_url = data["photo_url"]
            session.photo_required = True
        if data.get("signature_url"):
            session.signature_url = data["signature_url"]
            session.signature_required = True
        if data.get("supervisor_id"):
            session.supervisor_id = data["supervisor_id"]
            session.supervisor_approved_at = timezone.now()
        if data.get("qr_scanned"):
            session.qr_scanned = True
        session.note = data.get("note", "")
        session.is_resolved = True
        session.resolved_at = timezone.now()
        session.save()
        return Response(LockScreenSessionSerializer(session).data)
'''


ALARMS_URLS = r'''
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"alarm-rules", views.AlarmRuleViewSet)
router.register(r"alarm-events", views.AlarmEventViewSet)
router.register(r"alarm-escalations", views.AlarmEscalationViewSet)
router.register(r"alarm-shelves", views.AlarmShelveViewSet)
router.register(r"lock-screens", views.LockScreenSessionViewSet)

urlpatterns = router.urls
'''


ALARMS_ADMIN = r'''
from django.contrib import admin
from .models import AlarmRule, AlarmEvent, AlarmEscalation, AlarmShelve, LockScreenSession


@admin.register(AlarmRule)
class AlarmRuleAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "severity", "category", "source", "is_active", "priority", "trigger_count"]
    list_filter = ["severity", "category", "source", "is_active"]


@admin.register(AlarmEvent)
class AlarmEventAdmin(admin.ModelAdmin):
    list_display = ["message", "severity", "status", "source", "fired_at"]
    list_filter = ["severity", "status", "source"]


@admin.register(AlarmEscalation)
class AlarmEscalationAdmin(admin.ModelAdmin):
    list_display = ["rule", "level", "name", "timeout_seconds"]


@admin.register(AlarmShelve)
class AlarmShelveAdmin(admin.ModelAdmin):
    list_display = ["rule", "shelved_by", "expires_at", "is_active"]


@admin.register(LockScreenSession)
class LockScreenSessionAdmin(admin.ModelAdmin):
    list_display = ["user", "module", "scope", "is_resolved", "created_at"]
'''


# ============================================================
# 2. INCIDENTS
# ============================================================
INCIDENTS_MODELS = r'''
import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.core.models import TenantAwareModel


class IncidentPriority(models.TextChoices):
    CRITICAL = "critical", _("بحرانی")
    HIGH = "high", _("بالا")
    MEDIUM = "medium", _("متوسط")
    LOW = "low", _("کم")


class IncidentCategory(models.TextChoices):
    PROBLEM = "problem", _("مشکل")
    REQUEST = "request", _("درخواست")
    CHANGE = "change", _("تغییر")
    SECURITY = "security", _("امنیتی")
    MAINTENANCE = "maintenance", _("نگهداری")
    QUALITY = "quality", _("کیفیت")
    SAFETY = "safety", _("ایمنی")
    ENVIRONMENTAL = "environmental", _("زیست محیطی")
    OTHER = "other", _("سایر")


class IncidentStatus(models.TextChoices):
    NEW = "new", _("جدید")
    ASSIGNED = "assigned", _("اختصاص داده شده")
    IN_PROGRESS = "in_progress", _("در حال انجام")
    WAITING = "waiting", _("منتظر")
    RESOLVED = "resolved", _("رفع شده")
    CLOSED = "closed", _("بسته شده")
    CANCELLED = "cancelled", _("لغو شده")


class IncidentSource(models.TextChoices):
    ALARM = "alarm", _("هشدار")
    MANUAL = "manual", _("دستی")
    FORM = "form", _("فرم")
    API = "api", "API"
    EMAIL = "email", "Email"
    SYSTEM = "system", _("سیستم")
    SCHEDULED = "scheduled", _("برنامه‌ریزی شده")


class Incident(TenantAwareModel):
    """Main incident record."""
    title = models.CharField(max_length=500, verbose_name=_("عنوان"))
    description = models.TextField(verbose_name=_("توضیحات"))
    category = models.CharField(max_length=30, choices=IncidentCategory.choices, default=IncidentCategory.PROBLEM, verbose_name=_("دسته"))
    priority = models.CharField(max_length=20, choices=IncidentPriority.choices, default=IncidentPriority.MEDIUM, verbose_name=_("اولویت"))
    status = models.CharField(max_length=20, choices=IncidentStatus.choices, default=IncidentStatus.NEW, verbose_name=_("وضعیت"))
    source = models.CharField(max_length=20, choices=IncidentSource.choices, default=IncidentSource.MANUAL, verbose_name=_("منبع"))

    # Related objects
    alarm_event = models.ForeignKey("alarms.AlarmEvent", on_delete=models.SET_NULL, null=True, blank=True, related_name="incidents", verbose_name=_("رویداد هشدار"))
    alarm_rule = models.ForeignKey("alarms.AlarmRule", on_delete=models.SET_NULL, null=True, blank=True, related_name="incidents", verbose_name=_("قانون هشدار"))
    factory_area = models.CharField(max_length=255, blank=True, default="", verbose_name=_("محل"))
    machine = models.CharField(max_length=255, blank=True, default="", verbose_name=_("ماشین"))
    equipment = models.CharField(max_length=255, blank=True, default="", verbose_name=_("تجهیزات"))

    # Assignment
    assigned_to = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="incidents_assigned", verbose_name=_("اختصاص داده شده به"))
    assigned_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ اختصاص"))
    assigned_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="incidents_assigned_by", verbose_name=_("اختصاص داده شده توسط"))

    # SLA
    sla_deadline = models.DateTimeField(null=True, blank=True, verbose_name=_("مهلت SLA"))
    sla_breached = models.BooleanField(default=False, verbose_name=_("SLA نقض شد"))
    sla_breached_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ نقض SLA"))
    response_time_minutes = models.IntegerField(null=True, blank=True, verbose_name=_("زمان پاسخ (دقیقه)"))
    resolution_time_minutes = models.IntegerField(null=True, blank=True, verbose_name=_("زمان رفع (دقیقه)"))

    # Resolution
    resolved_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="incidents_resolved", verbose_name=_("رفع شده توسط"))
    resolved_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ رفع"))
    resolution = models.TextField(blank=True, default="", verbose_name=_("راه حل"))
    root_cause = models.TextField(blank=True, default="", verbose_name=_("علت ریشه‌ای"))

    # Cost
    estimated_cost = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True, verbose_name=_("هزینه تخمینی"))
    actual_cost = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True, verbose_name=_("هزینه واقعی"))
    downtime_minutes = models.IntegerField(null=True, blank=True, verbose_name=_("زمان توقف (دقیقه)"))

    # Impact
    impact_level = models.IntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(10)], verbose_name=_("سطح تأثیر"))
    affected_production = models.BooleanField(default=False, verbose_name=_("تولید تحت تأثیر"))
    affected_quality = models.BooleanField(default=False, verbose_name=_("کیفیت تحت تأثیر"))
    affected_safety = models.BooleanField(default=False, verbose_name=_("ایمنی تحت تأثیر"))

    # Metadata
    tags = models.JSONField(default=list, blank=True, verbose_name=_("برچسب‌ها"))
    closed_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="incidents_closed", verbose_name=_("بسته شده توسط"))
    closed_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ بسته شدن"))
    closed_note = models.TextField(blank=True, default="", verbose_name=_("یادداشت بسته شدن"))
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="incidents_created", verbose_name=_("ایجاد کننده"))
    incident_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ حادثه"))

    class Meta:
        verbose_name = _("حادثه")
        verbose_name_plural = _("حوادث")
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["tenant", "priority"]),
            models.Index(fields=["assigned_to", "status"]),
            models.Index(fields=["category", "status"]),
        ]

    def __str__(self):
        return f"[{self.get_priority_display()}] {self.title[:60]}"


class IncidentTimeline(TenantAwareModel):
    """Timeline/activity log for an incident."""
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name="timeline", verbose_name=_("حادثه"))
    action = models.CharField(max_length=100, verbose_name=_("اقدام"))
    description = models.TextField(verbose_name=_("توضیحات"))
    user = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, verbose_name=_("کاربر"))
    old_value = models.TextField(blank=True, default="", verbose_name=_("مقدار قبلی"))
    new_value = models.TextField(blank=True, default="", verbose_name=_("مقدار جدید"))
    metadata = models.JSONField(default=dict, blank=True, verbose_name=_("اطلاعات اضافی"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ"))

    class Meta:
        verbose_name = _("تایملاین حادثه")
        verbose_name_plural = _("تایملاین حوادث")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.action} - {self.incident.title[:30]}"


class IncidentAttachment(TenantAwareModel):
    """Files attached to an incident."""
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name="attachments", verbose_name=_("حادثه"))
    file = models.FileField(upload_to="incidents/%Y/%m/", verbose_name=_("فایل"))
    file_name = models.CharField(max_length=500, verbose_name=_("نام فایل"))
    file_size = models.IntegerField(default=0, verbose_name=_("اندازه فایل"))
    file_type = models.CharField(max_length=100, blank=True, default="", verbose_name=_("نوع فایل"))
    uploaded_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, verbose_name=_("بارگذاری شده توسط"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ"))

    class Meta:
        verbose_name = _("پیوست حادثه")
        verbose_name_plural = _("پیوست‌های حادثه")
        ordering = ["-created_at"]


class SLA(TenantAwareModel):
    """SLA definitions."""
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    code = models.SlugField(max_length=100, verbose_name=_("کد"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    category = models.CharField(max_length=30, choices=IncidentCategory.choices, verbose_name=_("دسته"))
    priority = models.CharField(max_length=20, choices=IncidentPriority.choices, verbose_name=_("اولویت"))

    # Response time
    response_time_minutes = models.IntegerField(verbose_name=_("زمان پاسخ (دقیقه)"))
    resolution_time_minutes = models.IntegerField(verbose_name=_("زمان رفع (دقیقه)"))

    # Business hours
    use_business_hours = models.BooleanField(default=False, verbose_name=_("ساعت کاری"))
    business_hours_start = models.TimeField(null=True, blank=True, verbose_name=_("شروع ساعت کاری"))
    business_hours_end = models.TimeField(null=True, blank=True, verbose_name=_("پایان ساعت کاری"))
    business_days = models.JSONField(default=list, blank=True, verbose_name=_("روزهای کاری"))

    # Escalation
    auto_escalate = models.BooleanField(default=False, verbose_name=_("سطح بالاتر خودکار"))
    escalate_after_minutes = models.IntegerField(default=0, verbose_name=_("سطح بالاتر بعد از (دقیقه)"))
    escalate_to_role = models.CharField(max_length=100, blank=True, default="", verbose_name=_("سطح بالاتر به نقش"))

    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))

    class Meta:
        verbose_name = "SLA"
        verbose_name_plural = "SLA‌ها"
        unique_together = [["tenant", "code"]]

    def __str__(self):
        return f"{self.name} ({self.get_priority_display()})"
'''


INCIDENTS_SERIALIZERS = r'''
from rest_framework import serializers
from .models import Incident, IncidentTimeline, IncidentAttachment, SLA


class IncidentListSerializer(serializers.ModelSerializer):
    priority_display = serializers.CharField(source="get_priority_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    category_display = serializers.CharField(source="get_category_display", read_only=True)
    assigned_to_name = serializers.CharField(source="assigned_to.get_full_name", read_only=True)

    class Meta:
        model = Incident
        fields = ["id", "title", "priority", "priority_display", "status", "status_display",
                  "category", "category_display", "assigned_to", "assigned_to_name",
                  "sla_deadline", "sla_breached", "created_at", "incident_at",
                  "estimated_cost", "downtime_minutes"]


class IncidentDetailSerializer(serializers.ModelSerializer):
    priority_display = serializers.CharField(source="get_priority_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    category_display = serializers.CharField(source="get_category_display", read_only=True)
    assigned_to_name = serializers.CharField(source="assigned_to.get_full_name", read_only=True)
    created_by_name = serializers.CharField(source="created_by.get_full_name", read_only=True)

    class Meta:
        model = Incident
        fields = "__all__"
        read_only_fields = ["tenant", "response_time_minutes", "resolution_time_minutes",
                           "sla_breached", "sla_breached_at", "created_at", "updated_at"]


class IncidentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Incident
        fields = "__all__"
        read_only_fields = ["tenant", "status", "response_time_minutes", "resolution_time_minutes",
                           "sla_breached", "sla_breached_at", "resolved_at", "closed_at",
                           "created_at", "updated_at"]


class IncidentTimelineSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.get_full_name", read_only=True)

    class Meta:
        model = IncidentTimeline
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]


class IncidentAttachmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = IncidentAttachment
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "file_size", "file_type"]


class SLASerializer(serializers.ModelSerializer):
    class Meta:
        model = SLA
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]
'''


INCIDENTS_VIEWS = r'''
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count, Avg, Sum
from django.utils import timezone
from .models import Incident, IncidentTimeline, IncidentAttachment, SLA
from .serializers import (
    IncidentListSerializer, IncidentDetailSerializer, IncidentCreateSerializer,
    IncidentTimelineSerializer, IncidentAttachmentSerializer, SLASerializer,
)


class IncidentViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filterset_fields = ["status", "priority", "category", "source", "assigned_to",
                        "sla_breached", "affected_production", "affected_quality", "affected_safety"]
    search_fields = ["title", "description", "root_cause", "resolution"]

    def get_serializer_class(self):
        if self.action == "list":
            return IncidentListSerializer
        if self.action == "create":
            return IncidentCreateSerializer
        return IncidentDetailSerializer

    def get_queryset(self):
        return Incident.objects.filter(tenant=self.request.tenant).select_related(
            "assigned_to", "created_by", "resolved_by"
        )

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def assign(self, request, pk=None):
        incident = self.get_object()
        user_id = request.data.get("user_id")
        if not user_id:
            return Response({"error": "user_id required"}, status=400)
        incident.assigned_to_id = user_id
        incident.assigned_by = request.user
        incident.assigned_at = timezone.now()
        if incident.status == "new":
            incident.status = "assigned"
        incident.save()
        IncidentTimeline.objects.create(
            tenant=request.tenant, incident=incident,
            action="assign", description=f"اختصاص به {incident.assigned_to}",
            user=request.user, new_value=str(user_id),
        )
        return Response(IncidentDetailSerializer(incident).data)

    @action(detail=True, methods=["post"])
    def start(self, request, pk=None):
        incident = self.get_object()
        incident.status = "in_progress"
        incident.save()
        IncidentTimeline.objects.create(
            tenant=request.tenant, incident=incident,
            action="start", description="شروع کار روی حادثه",
            user=request.user,
        )
        return Response(IncidentDetailSerializer(incident).data)

    @action(detail=True, methods=["post"])
    def resolve(self, request, pk=None):
        incident = self.get_object()
        resolution = request.data.get("resolution", "")
        root_cause = request.data.get("root_cause", "")
        actual_cost = request.data.get("actual_cost")
        downtime_minutes = request.data.get("downtime_minutes")

        incident.resolution = resolution
        incident.root_cause = root_cause
        incident.resolved_by = request.user
        incident.resolved_at = timezone.now()
        if actual_cost is not None:
            incident.actual_cost = actual_cost
        if downtime_minutes is not None:
            incident.downtime_minutes = downtime_minutes
        incident.status = "resolved"
        if incident.created_at:
            incident.resolution_time_minutes = int(
                (timezone.now() - incident.created_at).total_seconds() / 60
            )
        incident.save()
        IncidentTimeline.objects.create(
            tenant=request.tenant, incident=incident,
            action="resolve", description="حادثه رفع شد",
            user=request.user,
        )
        return Response(IncidentDetailSerializer(incident).data)

    @action(detail=True, methods=["post"])
    def close(self, request, pk=None):
        incident = self.get_object()
        note = request.data.get("note", "")
        incident.closed_by = request.user
        incident.closed_at = timezone.now()
        incident.closed_note = note
        incident.status = "closed"
        incident.save()
        IncidentTimeline.objects.create(
            tenant=request.tenant, incident=incident,
            action="close", description=note or "حادثه بسته شد",
            user=request.user,
        )
        return Response(IncidentDetailSerializer(incident).data)

    @action(detail=False, methods=["get"])
    def dashboard(self, request):
        tenant = request.tenant
        qs = Incident.objects.filter(tenant=tenant)
        return Response({
            "total": qs.count(),
            "open": qs.filter(status__in=["new", "assigned", "in_progress"]).count(),
            "resolved_today": qs.filter(status="resolved", resolved_at__date=timezone.now().date()).count(),
            "sla_breached": qs.filter(sla_breached=True).count(),
            "by_priority": qs.values("priority").annotate(count=Count("id")),
            "by_category": qs.values("category").annotate(count=Count("id")),
            "total_downtime": qs.aggregate(total=Sum("downtime_minutes"))["total"] or 0,
            "total_cost": qs.aggregate(total=Sum("actual_cost"))["total"] or 0,
            "avg_resolution_time": qs.filter(status="resolved").aggregate(
                avg=Avg("resolution_time_minutes")
            )["avg"] or 0,
        })

    @action(detail=True, methods=["post"])
    def add_timeline(self, request, pk=None):
        incident = self.get_object()
        serializer = IncidentTimelineSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(tenant=request.tenant, incident=incident, user=request.user)
        return Response(serializer.data, status=201)

    @action(detail=True, methods=["get"])
    def timeline(self, request, pk=None):
        incident = self.get_object()
        entries = incident.timeline.all()
        return Response(IncidentTimelineSerializer(entries, many=True).data)


class IncidentTimelineViewSet(viewsets.ModelViewSet):
    serializer_class = IncidentTimelineSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return IncidentTimeline.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class IncidentAttachmentViewSet(viewsets.ModelViewSet):
    serializer_class = IncidentAttachmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return IncidentAttachment.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, uploaded_by=self.request.user)


class SLAViewSet(viewsets.ModelViewSet):
    serializer_class = SLASerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["category", "priority", "is_active"]

    def get_queryset(self):
        return SLA.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)
'''


INCIDENTS_URLS = r'''
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"incidents", views.IncidentViewSet)
router.register(r"incident-timeline", views.IncidentTimelineViewSet)
router.register(r"incident-attachments", views.IncidentAttachmentViewSet)
router.register(r"slas", views.SLAViewSet)

urlpatterns = router.urls
'''


INCIDENTS_ADMIN = r'''
from django.contrib import admin
from .models import Incident, IncidentTimeline, IncidentAttachment, SLA


@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = ["title", "priority", "status", "category", "assigned_to", "sla_breached", "created_at"]
    list_filter = ["priority", "status", "category", "sla_breached"]


@admin.register(IncidentTimeline)
class IncidentTimelineAdmin(admin.ModelAdmin):
    list_display = ["incident", "action", "user", "created_at"]


@admin.register(IncidentAttachment)
class IncidentAttachmentAdmin(admin.ModelAdmin):
    list_display = ["incident", "file_name", "file_size", "uploaded_by", "created_at"]


@admin.register(SLA)
class SLAAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "category", "priority", "response_time_minutes", "is_active"]
'''


# ============================================================
# 3. WORKFLOWS
# ============================================================
WORKFLOWS_MODELS = r'''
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
'''


WORKFLOWS_SERIALIZERS = r'''
from rest_framework import serializers
from .models import WorkflowDefinition, WorkflowStep, WorkflowInstance, WorkflowApproval, WorkflowAssignment


class WorkflowStepSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkflowStep
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]


class WorkflowDefinitionSerializer(serializers.ModelSerializer):
    steps = WorkflowStepSerializer(many=True, read_only=True)
    instance_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = WorkflowDefinition
        fields = "__all__"
        read_only_fields = ["tenant", "version", "created_at", "updated_at"]


class WorkflowDefinitionListSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = WorkflowDefinition
        fields = ["id", "name", "code", "version", "status", "status_display",
                  "trigger_type", "timeout_hours", "created_at"]


class WorkflowInstanceSerializer(serializers.ModelSerializer):
    workflow_name = serializers.CharField(source="workflow.name", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = WorkflowInstance
        fields = "__all__"
        read_only_fields = ["tenant", "started_at", "completed_at", "timed_out_at",
                           "created_at", "updated_at"]


class WorkflowInstanceDetailSerializer(serializers.ModelSerializer):
    workflow_name = serializers.CharField(source="workflow.name", read_only=True)
    approvals = serializers.SerializerMethodField()

    class Meta:
        model = WorkflowInstance
        fields = "__all__"
        read_only_fields = ["tenant", "started_at", "completed_at", "timed_out_at",
                           "created_at", "updated_at"]

    def get_approvals(self, obj):
        return WorkflowApprovalSerializer(obj.approvals.all(), many=True).data


class WorkflowApprovalSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.get_full_name", read_only=True)

    class Meta:
        model = WorkflowApproval
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]


class WorkflowAssignmentSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.get_full_name", read_only=True)

    class Meta:
        model = WorkflowAssignment
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]
'''


WORKFLOWS_VIEWS = r'''
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count
from django.utils import timezone
from .models import WorkflowDefinition, WorkflowStep, WorkflowInstance, WorkflowApproval, WorkflowAssignment
from .serializers import (
    WorkflowDefinitionSerializer, WorkflowDefinitionListSerializer,
    WorkflowStepSerializer, WorkflowInstanceSerializer, WorkflowInstanceDetailSerializer,
    WorkflowApprovalSerializer, WorkflowAssignmentSerializer,
)


class WorkflowDefinitionViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filterset_fields = ["status", "trigger_type"]
    search_fields = ["name", "code", "description"]

    def get_serializer_class(self):
        if self.action == "list":
            return WorkflowDefinitionListSerializer
        return WorkflowDefinitionSerializer

    def get_queryset(self):
        return WorkflowDefinition.objects.filter(tenant=self.request.tenant).annotate(
            instance_count=Count("instances")
        )

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    def perform_update(self, serializer):
        serializer.save(updated_by=self.request.user)

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        wf = self.get_object()
        wf.status = "active"
        wf.save()
        return Response({"status": "active"})

    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        wf = self.get_object()
        wf.status = "inactive"
        wf.save()
        return Response({"status": "inactive"})


class WorkflowStepViewSet(viewsets.ModelViewSet):
    serializer_class = WorkflowStepSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return WorkflowStep.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class WorkflowInstanceViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filterset_fields = ["workflow", "status", "assigned_to"]
    search_fields = ["title", "description"]

    def get_serializer_class(self):
        if self.action in ("retrieve", "detail"):
            return WorkflowInstanceDetailSerializer
        return WorkflowInstanceSerializer

    def get_queryset(self):
        return WorkflowInstance.objects.filter(tenant=self.request.tenant).select_related("workflow")

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user,
                       started_at=timezone.now(), status="active")

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        instance = self.get_object()
        if instance.status != "active":
            return Response({"error": "فقط نمونه‌های فعال قابل تأیید هستند"}, status=400)
        comment = request.data.get("comment", "")
        step_id = request.data.get("step_id", instance.current_step)
        approval = WorkflowApproval.objects.create(
            tenant=request.tenant, instance=instance,
            step_id=step_id, step_name=step_id,
            decision="approved", comment=comment, user=request.user,
        )
        instance.status = "completed"
        instance.completed_at = timezone.now()
        instance.save()
        return Response(WorkflowInstanceDetailSerializer(instance).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        instance = self.get_object()
        if instance.status != "active":
            return Response({"error": "فقط نمونه‌های فعال قابل رد هستند"}, status=400)
        comment = request.data.get("comment", "")
        step_id = request.data.get("step_id", instance.current_step)
        WorkflowApproval.objects.create(
            tenant=request.tenant, instance=instance,
            step_id=step_id, step_name=step_id,
            decision="rejected", comment=comment, user=request.user,
        )
        instance.status = "rejected"
        instance.completed_at = timezone.now()
        instance.save()
        return Response(WorkflowInstanceDetailSerializer(instance).data)

    @action(detail=True, methods=["post"])
    def delegate(self, request, pk=None):
        instance = self.get_object()
        to_user_id = request.data.get("to_user_id")
        if not to_user_id:
            return Response({"error": "to_user_id required"}, status=400)
        comment = request.data.get("comment", "")
        step_id = request.data.get("step_id", instance.current_step)
        WorkflowApproval.objects.create(
            tenant=request.tenant, instance=instance,
            step_id=step_id, step_name=step_id,
            decision="delegated", comment=comment, user=request.user,
            delegated_to_id=to_user_id,
        )
        instance.assigned_to_id = to_user_id
        instance.save()
        return Response(WorkflowInstanceDetailSerializer(instance).data)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        instance = self.get_object()
        instance.status = "cancelled"
        instance.completed_at = timezone.now()
        instance.save()
        return Response({"status": "cancelled"})

    @action(detail=False, methods=["get"])
    def my_tasks(self, request):
        qs = self.get_queryset().filter(assigned_to=request.user, status="active")
        return Response(WorkflowInstanceSerializer(qs, many=True).data)

    @action(detail=False, methods=["get"])
    def dashboard(self, request):
        tenant = request.tenant
        qs = WorkflowInstance.objects.filter(tenant=tenant)
        return Response({
            "total": qs.count(),
            "active": qs.filter(status="active").count(),
            "completed": qs.filter(status="completed").count(),
            "rejected": qs.filter(status="rejected").count(),
            "my_active": qs.filter(assigned_to=request.user, status="active").count(),
            "by_status": qs.values("status").annotate(count=Count("id")),
            "by_workflow": qs.values("workflow__name").annotate(count=Count("id")),
        })


class WorkflowApprovalViewSet(viewsets.ModelViewSet):
    serializer_class = WorkflowApprovalSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return WorkflowApproval.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class WorkflowAssignmentViewSet(viewsets.ModelViewSet):
    serializer_class = WorkflowAssignmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return WorkflowAssignment.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)
'''


WORKFLOWS_URLS = r'''
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"workflows", views.WorkflowDefinitionViewSet)
router.register(r"workflow-steps", views.WorkflowStepViewSet)
router.register(r"workflow-instances", views.WorkflowInstanceViewSet)
router.register(r"workflow-approvals", views.WorkflowApprovalViewSet)
router.register(r"workflow-assignments", views.WorkflowAssignmentViewSet)

urlpatterns = router.urls
'''


WORKFLOWS_ADMIN = r'''
from django.contrib import admin
from .models import WorkflowDefinition, WorkflowStep, WorkflowInstance, WorkflowApproval, WorkflowAssignment


@admin.register(WorkflowDefinition)
class WorkflowDefinitionAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "version", "status", "trigger_type", "timeout_hours"]
    list_filter = ["status", "trigger_type"]


@admin.register(WorkflowStep)
class WorkflowStepAdmin(admin.ModelAdmin):
    list_display = ["workflow", "name", "step_type", "assignee_type", "sort_order"]


@admin.register(WorkflowInstance)
class WorkflowInstanceAdmin(admin.ModelAdmin):
    list_display = ["title", "workflow", "status", "assigned_to", "created_at"]
    list_filter = ["status"]


@admin.register(WorkflowApproval)
class WorkflowApprovalAdmin(admin.ModelAdmin):
    list_display = ["instance", "step_name", "decision", "user", "created_at"]


@admin.register(WorkflowAssignment)
class WorkflowAssignmentAdmin(admin.ModelAdmin):
    list_display = ["instance", "step_id", "user", "status"]
'''


# ============================================================
# 4. NOTIFY (Notification Engine)
# ============================================================
NOTIFY_MODELS = r'''
import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class ChannelType(models.TextChoices):
    IN_APP = "in_app", _("داخل برنامه")
    EMAIL = "email", "Email"
    SMS = "sms", "SMS"
    TELEGRAM = "telegram", "Telegram"
    WHATSAPP = "whatsapp", "WhatsApp"
    VOICE_CALL = "voice_call", _("تماس صوتی")
    SIGNAL_TOWER = "signal_tower", _("برج سیگنال")
    INDUSTRIAL_DISPLAY = "industrial_display", _("نمایشگر صنعتی")
    SLACK = "slack", "Slack"
    TEAMS = "teams", "Microsoft Teams"
    DISCORD = "discord", "Discord"
    WEBHOOK = "webhook", "Webhook"
    CUSTOM = "custom", _("سفارشی")


class NotificationPriority(models.TextChoices):
    CRITICAL = "critical", _("بحرانی")
    HIGH = "high", _("بالا")
    MEDIUM = "medium", _("متوسط")
    LOW = "low", _("کم")


class NotificationStatus(models.TextChoices):
    PENDING = "pending", _("در انتظار")
    SENT = "sent", _("ارسال شده")
    DELIVERED = "delivered", _("تحویل داده شده")
    READ = "read", _("خوانده شده")
    FAILED = "failed", _("ناموفق")
    CANCELLED = "cancelled", _("لغو شده")


class NotificationTemplate(TenantAwareModel):
    """Template for notification messages."""
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    code = models.SlugField(max_length=100, unique=True, verbose_name=_("کد"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))

    # Content per channel type
    subject = models.CharField(max_length=500, blank=True, default="", verbose_name=_("موضوع"))
    body = models.TextField(verbose_name=_("متن"))
    body_html = models.TextField(blank=True, default="", verbose_name=_("متن HTML"))
    short_body = models.CharField(max_length=255, blank=True, default="", verbose_name=_("متن کوتاه (SMS/Push)"))

    # Variables documentation
    variables = models.JSONField(default=list, blank=True, verbose_name=_("متغیرها"))
    channels = models.JSONField(default=list, blank=True, verbose_name=_("کانال‌های پشتیبانی شده"))

    # Design
    color = models.CharField(max_length=7, default="#2563eb", verbose_name=_("رنگ"))
    icon = models.CharField(max_length=50, blank=True, default="", verbose_name=_("آیکون"))

    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ ایجاد"))

    class Meta:
        verbose_name = _("قالب اعلان")
        verbose_name_plural = _("قالب‌های اعلان")
        ordering = ["name"]

    def __str__(self):
        return self.name


class NotificationChannel(TenantAwareModel):
    """Configuration for a notification channel."""
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    channel_type = models.CharField(max_length=30, choices=ChannelType.choices, verbose_name=_("نوع کانال"))
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))

    # Channel-specific config
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات"))
    # Email: {"smtp_host": "...", "smtp_port": 587, "username": "...", "password": "..."}
    # Telegram: {"bot_token": "...", "chat_id": "..."}
    # SMS: {"provider": "kavenegar", "api_key": "..."}
    # Slack: {"webhook_url": "..."}
    # Teams: {"webhook_url": "..."}
    # Discord: {"webhook_url": "..."}
    # WhatsApp: {"api_key": "...", "phone_number_id": "..."}
    # Voice: {"provider": "twilio", "account_sid": "...", "auth_token": "..."}

    # Rate limiting
    rate_limit_per_minute = models.IntegerField(default=60, verbose_name=_("محدودیت نرخ (دقیقه)"))
    cooldown_seconds = models.IntegerField(default=5, verbose_name=_("فاصله (ثانیه)"))

    priority = models.IntegerField(default=0, verbose_name=_("اولویت"))
    sort_order = models.IntegerField(default=0, verbose_name=_("ترتیب"))

    class Meta:
        verbose_name = _("کانال اعلان")
        verbose_name_plural = _("کانال‌های اعلان")
        ordering = ["sort_order", "name"]

    def __str__(self):
        return f"{self.name} ({self.get_channel_type_display()})"


class NotificationDispatch(TenantAwareModel):
    """A notification message that has been or will be dispatched."""
    template = models.ForeignKey(NotificationTemplate, on_delete=models.SET_NULL, null=True, blank=True, related_name="dispatches", verbose_name=_("قالب"))
    channel = models.ForeignKey(NotificationChannel, on_delete=models.SET_NULL, null=True, blank=True, related_name="dispatches", verbose_name=_("کانال"))

    # Recipient
    recipient_type = models.CharField(max_length=20, choices=[
        ("user", "کاربر"), ("role", "نقش"), ("channel", "کانال"),
        ("email", "Email"), ("phone", "تلفن"),
    ], default="user", verbose_name=_("نوع دریافت‌کننده"))
    recipient_id = models.CharField(max_length=255, blank=True, default="", verbose_name=_("شناسه دریافت‌کننده"))
    recipient_display = models.CharField(max_length=500, blank=True, default="", verbose_name=_("نمایش دریافت‌کننده"))

    # Content
    subject = models.CharField(max_length=500, blank=True, default="", verbose_name=_("موضوع"))
    body = models.TextField(verbose_name=_("متن"))
    body_html = models.TextField(blank=True, default="", verbose_name=_("متن HTML"))

    # Status
    status = models.CharField(max_length=20, choices=NotificationStatus.choices, default=NotificationStatus.PENDING, verbose_name=_("وضعیت"))
    priority = models.CharField(max_length=20, choices=NotificationPriority.choices, default=NotificationPriority.MEDIUM, verbose_name=_("اولویت"))
    error_message = models.TextField(blank=True, default="", verbose_name=_("پیام خطا"))
    retry_count = models.IntegerField(default=0, verbose_name=_("تعداد تلاش مجدد"))
    max_retries = models.IntegerField(default=3, verbose_name=_("حداکثر تلاش مجدد"))

    # Related alarm/incident/workflow
    related_object_type = models.CharField(max_length=100, blank=True, default="", verbose_name=_("نوع شیء مرتبط"))
    related_object_id = models.UUIDField(null=True, blank=True, verbose_name=_("شناسه شیء مرتبط"))

    # Delivery tracking
    sent_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ ارسال"))
    delivered_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ تحویل"))
    read_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ خواندن"))
    provider_message_id = models.CharField(max_length=500, blank=True, default="", verbose_name=_("شناسه پیامProvider"))
    scheduled_at = models.DateTimeField(null=True, blank=True, verbose_name=_("زمان برنامه‌ریزی شده"))

    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ ایجاد"))

    class Meta:
        verbose_name = _("ارسال اعلان")
        verbose_name_plural = _("ارسال‌های اعلان")
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["recipient_type", "recipient_id"]),
            models.Index(fields=["priority", "status"]),
        ]

    def __str__(self):
        return f"{self.get_channel_type_display()}: {self.subject[:40]}"


class NotificationRule(TenantAwareModel):
    """Rules defining who gets notified about what, when, and how."""
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))

    # Event matching
    event_type = models.CharField(max_length=100, verbose_name=_("نوع رویداد"))
    event_source = models.CharField(max_length=100, blank=True, default="", verbose_name=_("منبع رویداد"))
    conditions = models.JSONField(default=dict, blank=True, verbose_name=_("شرایط"))

    # Target
    target_users = models.JSONField(default=list, blank=True, verbose_name=_("کاربران هدف"))
    target_roles = models.JSONField(default=list, blank=True, verbose_name=_("نقش‌های هدف"))
    target_channels = models.JSONField(default=list, blank=True, verbose_name=_("کانال‌های هدف"))

    # Template
    template = models.ForeignKey(NotificationTemplate, on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_("قالب"))

    # Schedule
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))
    priority = models.IntegerField(default=0, verbose_name=_("اولویت"))
    cooldown_seconds = models.IntegerField(default=60, verbose_name=_("فاصله (ثانیه)"))

    # Escalation
    escalate_after_minutes = models.IntegerField(default=0, verbose_name=_("سطح بالاتر بعد از (دقیقه)"))
    escalate_to_channels = models.JSONField(default=list, blank=True, verbose_name=_("سطح بالاتر به کانال‌ها"))

    class Meta:
        verbose_name = _("قانون اعلان")
        verbose_name_plural = _("قوانین اعلان")
        ordering = ["-priority", "name"]

    def __str__(self):
        return self.name


class Subscriber(TenantAwareModel):
    """User notification preferences."""
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="notification_prefs", verbose_name=_("کاربر"))

    # Notification opt-in per type
    email_notifications = models.BooleanField(default=True, verbose_name=_("اعلان ایمیل"))
    sms_notifications = models.BooleanField(default=False, verbose_name=_("اعلان SMS"))
    push_notifications = models.BooleanField(default=True, verbose_name=_("اعلان Push"))
    telegram_notifications = models.BooleanField(default=False, verbose_name=_("اعلان Telegram"))
    whatsapp_notifications = models.BooleanField(default=False, verbose_name=_("اعلان WhatsApp"))

    # Contact info
    email = models.EmailField(blank=True, default="", verbose_name=_("ایمیل"))
    phone = models.CharField(max_length=20, blank=True, default="", verbose_name=_("تلفن"))
    telegram_id = models.CharField(max_length=100, blank=True, default="", verbose_name=_("Telegram ID"))
    whatsapp_number = models.CharField(max_length=20, blank=True, default="", verbose_name=_("شماره WhatsApp"))

    # Quiet hours
    quiet_hours_start = models.TimeField(null=True, blank=True, verbose_name=_("شروع ساعت سکوت"))
    quiet_hours_end = models.TimeField(null=True, blank=True, verbose_name=_("پایان ساعت سکوت"))
    quiet_hours_enabled = models.BooleanField(default=False, verbose_name=_("ساعت سکوت فعال"))

    # Channels override
    channel_subscriptions = models.JSONField(default=list, blank=True, verbose_name=_("اشتراک کانال‌ها"))
    # ["email", "sms", "telegram", ...]

    # Shift info
    shift = models.CharField(max_length=50, blank=True, default="", verbose_name=_("شیفت"))
    shift_pattern = models.JSONField(default=dict, blank=True, verbose_name=_("الگوی شیفت"))

    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ ایجاد"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("آخرین به‌روزرسانی"))

    class Meta:
        verbose_name = _("مشترک اعلان")
        verbose_name_plural = _("مشترکین اعلان")
        unique_together = [["tenant", "user"]]

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.user.email})"
'''


NOTIFY_SERIALIZERS = r'''
from rest_framework import serializers
from .models import NotificationTemplate, NotificationChannel, NotificationDispatch, NotificationRule, Subscriber


class NotificationTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationTemplate
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]


class NotificationChannelSerializer(serializers.ModelSerializer):
    channel_type_display = serializers.CharField(source="get_channel_type_display", read_only=True)

    class Meta:
        model = NotificationChannel
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]


class NotificationDispatchSerializer(serializers.ModelSerializer):
    channel_type = serializers.CharField(source="channel.channel_type", read_only=True)
    channel_name = serializers.CharField(source="channel.name", read_only=True)
    template_name = serializers.CharField(source="template.name", read_only=True)

    class Meta:
        model = NotificationDispatch
        fields = "__all__"
        read_only_fields = ["tenant", "sent_at", "delivered_at", "read_at",
                           "error_message", "retry_count", "created_at"]


class NotificationDispatchCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationDispatch
        fields = "__all__"
        read_only_fields = ["tenant", "status", "sent_at", "delivered_at", "read_at",
                           "error_message", "retry_count", "created_at"]


class NotificationRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationRule
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]


class SubscriberSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.get_full_name", read_only=True)

    class Meta:
        model = Subscriber
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]
'''


NOTIFY_VIEWS = r'''
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count
from django.utils import timezone
from .models import NotificationTemplate, NotificationChannel, NotificationDispatch, NotificationRule, Subscriber
from .serializers import (
    NotificationTemplateSerializer, NotificationChannelSerializer,
    NotificationDispatchSerializer, NotificationDispatchCreateSerializer,
    NotificationRuleSerializer, SubscriberSerializer,
)


class NotificationTemplateViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationTemplateSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["name", "code", "subject", "body"]

    def get_queryset(self):
        return NotificationTemplate.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class NotificationChannelViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationChannelSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["channel_type", "is_active"]

    def get_queryset(self):
        return NotificationChannel.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class NotificationDispatchViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filterset_fields = ["status", "priority", "channel", "recipient_type"]
    search_fields = ["subject", "body", "recipient_display"]

    def get_serializer_class(self):
        if self.action == "create":
            return NotificationDispatchCreateSerializer
        return NotificationDispatchSerializer

    def get_queryset(self):
        return NotificationDispatch.objects.filter(tenant=self.request.tenant).select_related("channel", "template")

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)

    @action(detail=True, methods=["post"])
    def mark_sent(self, request, pk=None):
        dispatch = self.get_object()
        dispatch.status = "sent"
        dispatch.sent_at = timezone.now()
        dispatch.save()
        return Response(NotificationDispatchSerializer(dispatch).data)

    @action(detail=True, methods=["post"])
    def mark_delivered(self, request, pk=None):
        dispatch = self.get_object()
        dispatch.status = "delivered"
        dispatch.delivered_at = timezone.now()
        dispatch.save()
        return Response(NotificationDispatchSerializer(dispatch).data)

    @action(detail=True, methods=["post"])
    def mark_read(self, request, pk=None):
        dispatch = self.get_object()
        dispatch.status = "read"
        dispatch.read_at = timezone.now()
        dispatch.save()
        return Response(NotificationDispatchSerializer(dispatch).data)

    @action(detail=True, methods=["post"])
    def retry(self, request, pk=None):
        dispatch = self.get_object()
        if dispatch.retry_count >= dispatch.max_retries:
            return Response({"error": "حداکثر تلاش مجدد انجام شده"}, status=400)
        dispatch.status = "pending"
        dispatch.retry_count += 1
        dispatch.error_message = ""
        dispatch.save()
        return Response(NotificationDispatchSerializer(dispatch).data)

    @action(detail=False, methods=["get"])
    def stats(self, request):
        tenant = request.tenant
        qs = NotificationDispatch.objects.filter(tenant=tenant)
        return Response({
            "total": qs.count(),
            "pending": qs.filter(status="pending").count(),
            "sent": qs.filter(status="sent").count(),
            "delivered": qs.filter(status="delivered").count(),
            "failed": qs.filter(status="failed").count(),
            "by_channel": qs.values("channel__name", "channel__channel_type").annotate(
                count=Count("id")
            ),
        })


class NotificationRuleViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationRuleSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["event_type", "event_source", "is_active"]

    def get_queryset(self):
        return NotificationRule.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class SubscriberViewSet(viewsets.ModelViewSet):
    serializer_class = SubscriberSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["user__email", "user__first_name", "user__last_name"]

    def get_queryset(self):
        return Subscriber.objects.filter(tenant=self.request.tenant).select_related("user")

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)

    @action(detail=False, methods=["get"])
    def my_prefs(self, request):
        sub, _ = Subscriber.objects.get_or_create(
            tenant=request.tenant, user=request.user,
            defaults={"email": request.user.email},
        )
        return Response(SubscriberSerializer(sub).data)

    @action(detail=False, methods=["post"])
    def update_my_prefs(self, request):
        sub, _ = Subscriber.objects.get_or_create(
            tenant=request.tenant, user=request.user,
        )
        serializer = SubscriberSerializer(sub, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
'''


NOTIFY_URLS = r'''
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"notification-templates", views.NotificationTemplateViewSet)
router.register(r"notification-channels", views.NotificationChannelViewSet)
router.register(r"notification-dispatches", views.NotificationDispatchViewSet)
router.register(r"notification-rules", views.NotificationRuleViewSet)
router.register(r"subscribers", views.SubscriberViewSet)

urlpatterns = router.urls
'''


NOTIFY_ADMIN = r'''
from django.contrib import admin
from .models import NotificationTemplate, NotificationChannel, NotificationDispatch, NotificationRule, Subscriber


@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "is_active"]
    list_filter = ["is_active"]


@admin.register(NotificationChannel)
class NotificationChannelAdmin(admin.ModelAdmin):
    list_display = ["name", "channel_type", "is_active", "priority"]
    list_filter = ["channel_type", "is_active"]


@admin.register(NotificationDispatch)
class NotificationDispatchAdmin(admin.ModelAdmin):
    list_display = ["subject", "channel", "status", "priority", "recipient_display", "created_at"]
    list_filter = ["status", "priority"]


@admin.register(NotificationRule)
class NotificationRuleAdmin(admin.ModelAdmin):
    list_display = ["name", "event_type", "is_active", "priority"]
    list_filter = ["event_type", "is_active"]


@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display = ["user", "email", "is_active", "shift"]
    list_filter = ["is_active"]
'''


# ============================================================
# 5. CAPA
# ============================================================
CAPA_MODELS = r'''
import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class CAPAType(models.TextChoices):
    CORRECTIVE = "corrective", _("اقدام اصلاحی")
    PREVENTIVE = "preventive", _("اقدام پیشگیرانه")


class CAPAStatus(models.TextChoices):
    DRAFT = "draft", _("پیش‌نویس")
    OPEN = "open", _("باز")
    IN_PROGRESS = "in_progress", _("در حال انجام")
    REVIEW = "review", _("در حال بررسی")
    APPROVED = "approved", _("تأیید شده")
    IMPLEMENTED = "implemented", _("اجرا شده")
    VERIFIED = "verified", _("تأیید اثربخشی")
    CLOSED = "closed", _("بسته شده")
    CANCELLED = "cancelled", _("لغو شده")


class CAPAPriority(models.TextChoices):
    CRITICAL = "critical", _("بحرانی")
    HIGH = "high", _("بالا")
    MEDIUM = "medium", _("متوسط")
    LOW = "low", _("کم")


class CAPASource(models.TextChoices):
    INCIDENT = "incident", _("حادثه")
    AUDIT = "audit", _("بازرسی")
    COMPLAINT = "complaint", _("شکایت")
    OBSERVATION = "observation", _("مشاهده")
    TARGET = "target", _("هدف")
    IMPROVEMENT = "improvement", _("بهبود")
    OTHER = "other", _("سایر")


class CAPARequest(TenantAwareModel):
    """Corrective and Preventive Action request."""
    title = models.CharField(max_length=500, verbose_name=_("عنوان"))
    description = models.TextField(verbose_name=_("توضیحات"))
    capa_type = models.CharField(max_length=20, choices=CAPAType.choices, default=CAPAType.CORRECTIVE, verbose_name=_("نوع"))
    status = models.CharField(max_length=20, choices=CAPAStatus.choices, default=CAPAStatus.DRAFT, verbose_name=_("وضعیت"))
    priority = models.CharField(max_length=20, choices=CAPAPriority.choices, default=CAPAPriority.MEDIUM, verbose_name=_("اولویت"))
    source = models.CharField(max_length=20, choices=CAPASource.choices, default=CAPASource.INCIDENT, verbose_name=_("منبع"))

    # Related objects
    incident = models.ForeignKey("incidents.Incident", on_delete=models.SET_NULL, null=True, blank=True, related_name="capas", verbose_name=_("حادثه"))
    alarm_event = models.ForeignKey("alarms.AlarmEvent", on_delete=models.SET_NULL, null=True, blank=True, related_name="capas", verbose_name=_("رویداد هشدار"))

    # Problem description
    problem_description = models.TextField(verbose_name=_("شرح مشکل"))
    root_cause = models.TextField(blank=True, default="", verbose_name=_("علت ریشه‌ای"))
    root_cause_category = models.CharField(max_length=100, blank=True, default="", verbose_name=_("دسته علت ریشه‌ای"))

    # 5-Why analysis
    why1 = models.TextField(blank=True, default="", verbose_name=_("چرا ۱"))
    why2 = models.TextField(blank=True, default="", verbose_name=_("چرا ۲"))
    why3 = models.TextField(blank=True, default="", verbose_name=_("چرا ۳"))
    why4 = models.TextField(blank=True, default="", verbose_name=_("چرا ۴"))
    why5 = models.TextField(blank=True, default="", verbose_name=_("چرا ۵"))
    why_conclusion = models.TextField(blank=True, default="", verbose_name=_("نتیجه ۵ چرا"))

    # Fishbone (JSON)
    fishbone_data = models.JSONField(default=dict, blank=True, verbose_name=_("داده‌های استخوان ماهی"))

    # Action plan
    action_plan = models.TextField(blank=True, default="", verbose_name=_("برنامه اقدام"))
    proposed_actions = models.TextField(blank=True, default="", verbose_name=_("اقدامات پیشنهادی"))

    # Assignment
    assigned_to = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="capa_assigned", verbose_name=_("اختصاص داده شده به"))
    assigned_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ اختصاص"))

    # Deadlines
    target_date = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ هدف"))
    review_date = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ بررسی"))
    implemented_date = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ اجرا"))
    verified_date = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ تأیید اثربخشی"))
    closed_date = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ بسته شدن"))

    # Effectiveness
    effectiveness_score = models.IntegerField(null=True, blank=True, verbose_name=_("امتیاز اثربخشی"))
    effectiveness_notes = models.TextField(blank=True, default="", verbose_name=_("یادداشت اثربخشی"))
    is_effective = models.BooleanField(default=False, verbose_name=_("موثر است؟"))
    verification_method = models.CharField(max_length=255, blank=True, default="", verbose_name=_("روش تأیید"))

    # Cost
    estimated_cost = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True, verbose_name=_("هزینه تخمینی"))
    actual_cost = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True, verbose_name=_("هزینه واقعی"))
    savings = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True, verbose_name=_("صرفه‌جویی"))

    # Review
    reviewed_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="capa_reviewed", verbose_name=_("بررسی شده توسط"))
    reviewed_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ بررسی"))
    review_notes = models.TextField(blank=True, default="", verbose_name=_("یادداشت بررسی"))

    # Verification
    verified_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="capa_verified", verbose_name=_("تأیید شده توسط"))

    # Metadata
    tags = models.JSONField(default=list, blank=True, verbose_name=_("برچسب‌ها"))
    department = models.CharField(max_length=255, blank=True, default="", verbose_name=_("دپارتمان"))
    location = models.CharField(max_length=255, blank=True, default="", verbose_name=_("موقعیت"))
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="capa_created", verbose_name=_("ایجاد کننده"))

    class Meta:
        verbose_name = "CAPA"
        verbose_name_plural = "CAPA‌ها"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["tenant", "capa_type"]),
            models.Index(fields=["assigned_to", "status"]),
            models.Index(fields=["priority", "status"]),
        ]

    def __str__(self):
        return f"[{self.get_capa_type_display()}] {self.title[:60]}"


class CAPAAction(TenantAwareModel):
    """Individual action items within a CAPA."""
    capa = models.ForeignKey(CAPARequest, on_delete=models.CASCADE, related_name="actions", verbose_name=_("CAPA"))
    title = models.CharField(max_length=500, verbose_name=_("عنوان"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))

    status = models.CharField(max_length=20, choices=[
        ("open", "باز"), ("in_progress", "در حال انجام"),
        ("completed", "تکمیل شده"), ("cancelled", "لغو شده"),
    ], default="open", verbose_name=_("وضعیت"))

    assigned_to = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="capa_actions", verbose_name=_("اختصاص داده شده به"))
    due_date = models.DateTimeField(null=True, blank=True, verbose_name=_("مهلت"))
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ تکمیل"))
    completed_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="capa_actions_completed", verbose_name=_("تکمیل شده توسط"))
    notes = models.TextField(blank=True, default="", verbose_name=_("یادداشت‌ها"))
    sort_order = models.IntegerField(default=0, verbose_name=_("ترتیب"))

    class Meta:
        verbose_name = _("اقدام CAPA")
        verbose_name_plural = _("اقدامات CAPA")
        ordering = ["capa", "sort_order"]

    def __str__(self):
        return f"{self.capa.title[:30]} → {self.title[:40]}"


class CAPAAttachment(TenantAwareModel):
    """Files attached to a CAPA."""
    capa = models.ForeignKey(CAPARequest, on_delete=models.CASCADE, related_name="attachments", verbose_name=_("CAPA"))
    file = models.FileField(upload_to="capa/%Y/%m/", verbose_name=_("فایل"))
    file_name = models.CharField(max_length=500, verbose_name=_("نام فایل"))
    file_size = models.IntegerField(default=0, verbose_name=_("اندازه فایل"))
    file_type = models.CharField(max_length=100, blank=True, default="", verbose_name=_("نوع فایل"))
    uploaded_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, verbose_name=_("بارگذاری شده توسط"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ"))

    class Meta:
        verbose_name = _("پیوست CAPA")
        verbose_name_plural = _("پیوست‌های CAPA")
        ordering = ["-created_at"]


class CAPATimeline(TenantAwareModel):
    """Timeline/activity log for CAPA."""
    capa = models.ForeignKey(CAPARequest, on_delete=models.CASCADE, related_name="timeline", verbose_name=_("CAPA"))
    action = models.CharField(max_length=100, verbose_name=_("اقدام"))
    description = models.TextField(verbose_name=_("توضیحات"))
    user = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, verbose_name=_("کاربر"))
    old_value = models.TextField(blank=True, default="", verbose_name=_("مقدار قبلی"))
    new_value = models.TextField(blank=True, default="", verbose_name=_("مقدار جدید"))
    metadata = models.JSONField(default=dict, blank=True, verbose_name=_("اطلاعات اضافی"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ"))

    class Meta:
        verbose_name = _("تایملاین CAPA")
        verbose_name_plural = _("تایملاین CAPA")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.action} - {self.capa.title[:30]}"
'''


CAPA_SERIALIZERS = r'''
from rest_framework import serializers
from .models import CAPARequest, CAPAAction, CAPAAttachment, CAPATimeline


class CAPAActionSerializer(serializers.ModelSerializer):
    assigned_to_name = serializers.CharField(source="assigned_to.get_full_name", read_only=True)

    class Meta:
        model = CAPAAction
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]


class CAPARequestListSerializer(serializers.ModelSerializer):
    capa_type_display = serializers.CharField(source="get_capa_type_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    priority_display = serializers.CharField(source="get_priority_display", read_only=True)
    assigned_to_name = serializers.CharField(source="assigned_to.get_full_name", read_only=True)

    class Meta:
        model = CAPARequest
        fields = ["id", "title", "capa_type", "capa_type_display", "status", "status_display",
                  "priority", "priority_display", "source", "assigned_to", "assigned_to_name",
                  "target_date", "is_effective", "created_at"]


class CAPARequestDetailSerializer(serializers.ModelSerializer):
    actions = CAPAActionSerializer(many=True, read_only=True)
    capa_type_display = serializers.CharField(source="get_capa_type_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = CAPARequest
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]


class CAPARequestCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CAPARequest
        fields = "__all__"
        read_only_fields = ["tenant", "status", "effectiveness_score", "is_effective",
                           "reviewed_at", "implemented_date", "verified_date", "closed_date",
                           "created_at", "updated_at"]


class CAPAAttachmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = CAPAAttachment
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]


class CAPATimelineSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.get_full_name", read_only=True)

    class Meta:
        model = CAPATimeline
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]
'''


CAPA_VIEWS = r'''
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count, Avg, Sum
from django.utils import timezone
from .models import CAPARequest, CAPAAction, CAPAAttachment, CAPATimeline
from .serializers import (
    CAPARequestListSerializer, CAPARequestDetailSerializer, CAPARequestCreateSerializer,
    CAPAActionSerializer, CAPAAttachmentSerializer, CAPATimelineSerializer,
)


class CAPARequestViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filterset_fields = ["status", "capa_type", "priority", "source", "assigned_to",
                        "is_effective", "department"]
    search_fields = ["title", "description", "problem_description", "root_cause"]

    def get_serializer_class(self):
        if self.action == "list":
            return CAPARequestListSerializer
        if self.action == "create":
            return CAPARequestCreateSerializer
        return CAPARequestDetailSerializer

    def get_queryset(self):
        return CAPARequest.objects.filter(tenant=self.request.tenant).select_related(
            "assigned_to", "created_by", "incident"
        )

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        capa = self.get_object()
        if capa.status != "draft":
            return Response({"error": "فقط پیش‌نویس‌ها قابل ارسال هستند"}, status=400)
        capa.status = "open"
        capa.save()
        CAPATimeline.objects.create(
            tenant=request.tenant, capa=capa,
            action="submit", description="CAPA ارسال شد",
            user=request.user,
        )
        return Response(CAPARequestDetailSerializer(capa).data)

    @action(detail=True, methods=["post"])
    def start(self, request, pk=None):
        capa = self.get_object()
        capa.status = "in_progress"
        capa.assigned_to = request.user
        capa.assigned_at = timezone.now()
        capa.save()
        CAPATimeline.objects.create(
            tenant=request.tenant, capa=capa,
            action="start", description="شروع کار روی CAPA",
            user=request.user,
        )
        return Response(CAPARequestDetailSerializer(capa).data)

    @action(detail=True, methods=["post"])
    def submit_for_review(self, request, pk=None):
        capa = self.get_object()
        capa.status = "review"
        capa.save()
        CAPATimeline.objects.create(
            tenant=request.tenant, capa=capa,
            action="submit_review", description="CAPA برای بررسی ارسال شد",
            user=request.user,
        )
        return Response(CAPARequestDetailSerializer(capa).data)

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        capa = self.get_object()
        if capa.status != "review":
            return Response({"error": "CAPA در وضعیت بررسی نیست"}, status=400)
        capa.status = "approved"
        capa.reviewed_by = request.user
        capa.reviewed_at = timezone.now()
        capa.review_notes = request.data.get("notes", "")
        capa.save()
        CAPATimeline.objects.create(
            tenant=request.tenant, capa=capa,
            action="approve", description="CAPA تأیید شد",
            user=request.user,
        )
        return Response(CAPARequestDetailSerializer(capa).data)

    @action(detail=True, methods=["post"])
    def implement(self, request, pk=None):
        capa = self.get_object()
        capa.status = "implemented"
        capa.implemented_date = timezone.now()
        capa.save()
        CAPATimeline.objects.create(
            tenant=request.tenant, capa=capa,
            action="implement", description="CAPA اجرا شد",
            user=request.user,
        )
        return Response(CAPARequestDetailSerializer(capa).data)

    @action(detail=True, methods=["post"])
    def verify(self, request, pk=None):
        capa = self.get_object()
        score = request.data.get("effectiveness_score")
        is_effective = request.data.get("is_effective", False)
        notes = request.data.get("notes", "")
        method = request.data.get("verification_method", "")

        capa.status = "verified" if is_effective else "implemented"
        capa.is_effective = is_effective
        capa.effectiveness_score = score
        capa.effectiveness_notes = notes
        capa.verification_method = method
        capa.verified_by = request.user
        capa.verified_date = timezone.now()
        capa.save()
        CAPATimeline.objects.create(
            tenant=request.tenant, capa=capa,
            action="verify",
            description="تأیید اثربخشی: " + ("موثر" if is_effective else "غیرموثر"),
            user=request.user,
        )
        return Response(CAPARequestDetailSerializer(capa).data)

    @action(detail=True, methods=["post"])
    def close(self, request, pk=None):
        capa = self.get_object()
        capa.status = "closed"
        capa.closed_date = timezone.now()
        capa.save()
        CAPATimeline.objects.create(
            tenant=request.tenant, capa=capa,
            action="close", description="CAPA بسته شد",
            user=request.user,
        )
        return Response(CAPARequestDetailSerializer(capa).data)

    @action(detail=False, methods=["get"])
    def dashboard(self, request):
        tenant = request.tenant
        qs = CAPARequest.objects.filter(tenant=tenant)
        return Response({
            "total": qs.count(),
            "open": qs.filter(status__in=["draft", "open", "in_progress"]).count(),
            "closed": qs.filter(status="closed").count(),
            "verified_effective": qs.filter(is_effective=True).count(),
            "by_type": qs.values("capa_type").annotate(count=Count("id")),
            "by_status": qs.values("status").annotate(count=Count("id")),
            "by_priority": qs.values("priority").annotate(count=Count("id")),
            "total_cost": qs.aggregate(total=Sum("actual_cost"))["total"] or 0,
            "total_savings": qs.aggregate(total=Sum("savings"))["total"] or 0,
        })


class CAPAActionViewSet(viewsets.ModelViewSet):
    serializer_class = CAPAActionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return CAPAAction.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        action = self.get_object()
        action.status = "completed"
        action.completed_at = timezone.now()
        action.completed_by = request.user
        action.notes = request.data.get("notes", "")
        action.save()
        return Response(CAPAActionSerializer(action).data)


class CAPAAttachmentViewSet(viewsets.ModelViewSet):
    serializer_class = CAPAAttachmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return CAPAAttachment.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, uploaded_by=self.request.user)


class CAPATimelineViewSet(viewsets.ModelViewSet):
    serializer_class = CAPATimelineSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return CAPATimeline.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)
'''


CAPA_URLS = r'''
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"capa-requests", views.CAPARequestViewSet)
router.register(r"capa-actions", views.CAPAActionViewSet)
router.register(r"capa-attachments", views.CAPAAttachmentViewSet)
router.register(r"capa-timeline", views.CAPATimelineViewSet)

urlpatterns = router.urls
'''


CAPA_ADMIN = r'''
from django.contrib import admin
from .models import CAPARequest, CAPAAction, CAPAAttachment, CAPATimeline


@admin.register(CAPARequest)
class CAPARequestAdmin(admin.ModelAdmin):
    list_display = ["title", "capa_type", "status", "priority", "source", "assigned_to", "is_effective", "created_at"]
    list_filter = ["capa_type", "status", "priority", "source", "is_effective"]


@admin.register(CAPAAction)
class CAPAActionAdmin(admin.ModelAdmin):
    list_display = ["capa", "title", "status", "assigned_to", "due_date"]
    list_filter = ["status"]


@admin.register(CAPAAttachment)
class CAPAAttachmentAdmin(admin.ModelAdmin):
    list_display = ["capa", "file_name", "file_size", "uploaded_by", "created_at"]


@admin.register(CAPATimeline)
class CAPATimelineAdmin(admin.ModelAdmin):
    list_display = ["capa", "action", "user", "created_at"]
'''


# ============================================================
# APP CONFIGS
# ============================================================
APP_CONFIGS = {
    "alarms": r'''
from django.apps import AppConfig


class AlarmsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.alarms"
    verbose_name = "Alarms Engine"
''',
    "incidents": r'''
from django.apps import AppConfig


class IncidentsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.incidents"
    verbose_name = "Incident Management"
''',
    "workflows": r'''
from django.apps import AppConfig


class WorkflowsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.workflows"
    verbose_name = "Workflow Engine"
''',
    "notify": r'''
from django.apps import AppConfig


class NotifyConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.notify"
    verbose_name = "Notification Engine"
''',
    "capa": r'''
from django.apps import AppConfig


class CapaConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.capa"
    verbose_name = "CAPA Management"
''',
}


# ============================================================
# MAIN
# ============================================================
def generate_app(app_name, models_code, serializers_code, views_code, urls_code, admin_code):
    app_path = os.path.join(APPS_DIR, app_name)
    files = {
        "__init__.py": "",
        "apps.py": APP_CONFIGS[app_name],
        "models.py": models_code,
        "serializers.py": serializers_code,
        "views.py": views_code,
        "urls.py": urls_code,
        "admin.py": admin_code,
    }
    for fname, content in files.items():
        write(os.path.join(app_path, fname), content)


def main():
    print("=" * 60)
    print("FactoryOS Phase 3 — Backend Generator")
    print("=" * 60)
    apps = [
        ("alarms", ALARMS_MODELS, ALARMS_SERIALIZERS, ALARMS_VIEWS, ALARMS_URLS, ALARMS_ADMIN),
        ("incidents", INCIDENTS_MODELS, INCIDENTS_SERIALIZERS, INCIDENTS_VIEWS, INCIDENTS_URLS, INCIDENTS_ADMIN),
        ("workflows", WORKFLOWS_MODELS, WORKFLOWS_SERIALIZERS, WORKFLOWS_VIEWS, WORKFLOWS_URLS, WORKFLOWS_ADMIN),
        ("notify", NOTIFY_MODELS, NOTIFY_SERIALIZERS, NOTIFY_VIEWS, NOTIFY_URLS, NOTIFY_ADMIN),
        ("capa", CAPA_MODELS, CAPA_SERIALIZERS, CAPA_VIEWS, CAPA_URLS, CAPA_ADMIN),
    ]
    for name, models, serializers, views, urls, admin in apps:
        print(f"\n--- {name.upper()} ---")
        generate_app(name, models, serializers, views, urls, admin)

    print("\n" + "=" * 60)
    print("OK All 5 Phase 3 apps generated successfully!")
    print(f"  Location: {APPS_DIR}/alarms, incidents, workflows, notify, capa")
    print("=" * 60)
    print("\n# Next steps:")
    print("  1. Add to settings/base.py INSTALLED_APPS")
    print("  2. Add to config/urls.py")
    print("  3. Run validation")


if __name__ == "__main__":
    main()
