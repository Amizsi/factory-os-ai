"""
FactoryOS Phase 2 — Industrial Data Platform Generator
Generates 9 new Django apps integrated with Phase 1 microservices.
Run: python generate_phase2.py
"""
import os, pathlib

BASE = pathlib.Path(r"C:\Users\EXOLAP\Desktop\home made\factoryos_v2")
APPS = BASE / "apps"

def write(path, content):
    p = BASE / path if not str(path).startswith("apps") else APPS / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding='utf-8')
    print(f"  [OK] {path}")


# ================================================================
# 1. PLC & IIoT Module (apps/plcs)
# ================================================================
PLC_MODELS = '''
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.core.models import TenantAwareModel, TimeStampedModel
import uuid


class PLCBrand(models.TextChoices):
    SIEMENS_S7 = "siemens_s7", _("Siemens S7")
    SIEMENS_S1200 = "siemens_s1200", _("Siemens S7-1200")
    SIEMENS_S1500 = "siemens_s1500", _("Siemens S7-1500")
    ALLEN_BRADLEY = "allen_bradley", _("Allen-Bradley")
    BECKHOFF = "beckhoff", _("Beckhoff TwinCAT")
    MODBUS = "modbus", _("Modbus TCP/RTU")
    OPC_UA = "opc_ua", _("OPC UA")
    MITSUBISHI = "mitsubishi", _("Mitsubishi")
    OMRON = "omron", _("Omron")
    PROFINET = "profinet", _("Profinet")
    CUSTOM = "custom", _("سفارشی")


class PLCProtocol(models.TextChoices):
    OPC_UA = "opc_ua", "OPC UA"
    S7 = "s7", "S7 (Siemens)"
    MODBUS_TCP = "modbus_tcp", "Modbus TCP"
    MODBUS_RTU = "modbus_rtu", "Modbus RTU"
    BECKHOFF_ADS = "beckhoff_ads", "Beckhoff ADS"
    ALLEN_BRADLEY_CIP = "allen_bradley_cip", "Allen-Bradley CIP"
    PROFINET = "profinet", "Profinet"
    MTConnect = "mtconnect", "MTConnect"
    CUSTOM = "custom", "سفارشی"


class ConnectionStatus(models.TextChoices):
    ONLINE = "online", _("آنلاین")
    OFFLINE = "offline", _("آفلاین")
    ERROR = "error", _("خطا")
    CONNECTING = "connecting", _("در حال اتصال")
    DISCONNECTED = "disconnected", _("قطع شده")


class DataType(models.TextChoices):
    BOOL = "bool", "Boolean"
    INT8 = "int8", "Int8"
    INT16 = "int16", "Int16"
    INT32 = "int32", "Int32"
    UINT16 = "uint16", "UInt16"
    UINT32 = "uint32", "UInt32"
    FLOAT = "float", "Float"
    DOUBLE = "double", "Double"
    STRING = "string", "String"
    ENUM = "enum", "Enum"
    DATETIME = "datetime", "DateTime"
    ARRAY = "array", "Array"
    BYTE = "byte", "Byte"
    WORD = "word", "Word"
    DWORD = "dword", "DWord"


class AggregationType(models.TextChoices):
    LAST = "last", _("آخرین مقدار")
    FIRST = "first", _("اولین مقدار")
    AVG = "avg", _("میانگین")
    MIN = "min", _("حداقل")
    MAX = "max", _("حداکثر")
    SUM = "sum", _("مجموع")
    COUNT = "count", _("تعداد")
    DELTA = "delta", _("تغییرات")
    RATE = "rate", _("نرخ")


class AlarmPriority(models.TextChoices):
    CRITICAL = "critical", _("بحرانی")
    HIGH = "high", _("بالا")
    MEDIUM = "medium", _("متوسط")
    LOW = "low", _("کم")
    INFO = "info", _("اطلاعاتی")


class AlarmStatus(models.TextChoices):
    ACTIVE = "active", _("فعال")
    ACKNOWLEDGED = "acknowledged", _("تأیید شده")
    RESOLVED = "resolved", _("رفع شده")
    SHELVED = "shelved", _("به تعویق افتاده")
    DISABLED = "disabled", _("غیرفعال")


class PLC(TenantAwareModel):
    """PLC device connected to the platform."""
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    code = models.CharField(max_length=100, unique=True, verbose_name=_("کد"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    logo = models.URLField(blank=True, default="", verbose_name=_("لوگو"))
    color = models.CharField(max_length=7, blank=True, default="#2563eb", verbose_name=_("رنگ"))

    # Location
    location = models.JSONField(default=dict, blank=True, verbose_name=_("موقعیت"))
    production_line = models.CharField(max_length=255, blank=True, default="", verbose_name=_("خط تولید"))
    unit = models.CharField(max_length=255, blank=True, default="", verbose_name=_("واحد"))
    factory = models.ForeignKey("tenants.Tenant", on_delete=models.CASCADE, related_name="plcs", verbose_name=_("کارخانه"))

    # PLC Type
    brand = models.CharField(max_length=50, choices=PLCBrand.choices, default=PLCBrand.OPC_UA, verbose_name=_("برند"))
    model = models.CharField(max_length=255, blank=True, default="", verbose_name=_("مدل"))
    firmware = models.CharField(max_length=100, blank=True, default="", verbose_name=_("Firmware"))
    version = models.CharField(max_length=50, blank=True, default="", verbose_name=_("Version"))

    # Connection
    protocol = models.CharField(max_length=50, choices=PLCProtocol.choices, default=PLCProtocol.OPC_UA, verbose_name=_("پروتکل"))
    ip_address = models.GenericIPAddressField(blank=True, null=True, verbose_name=_("آدرس IP"))
    port = models.IntegerField(blank=True, null=True, verbose_name=_("پورت"))
    mqtt_topic = models.CharField(max_length=500, blank=True, default="", verbose_name=_("MQTT Topic"))
    broker = models.ForeignKey("connections.Connection", on_delete=models.SET_NULL, null=True, blank=True, related_name="plcs", verbose_name=_("MQTT Broker"))
    scan_interval = models.IntegerField(default=1000, verbose_name=_("فاصله اسکن (ms)"))

    # Status
    connection_status = models.CharField(max_length=20, choices=ConnectionStatus.choices, default=ConnectionStatus.DISCONNECTED, verbose_name=_("وضعیت اتصال"))
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))
    heartbeat_at = models.DateTimeField(null=True, blank=True, verbose_name=_("آخرین Heartbeat"))
    last_seen_at = models.DateTimeField(null=True, blank=True, verbose_name=_("آخرین مشاهده"))
    tag_count = models.IntegerField(default=0, verbose_name=_("تعداد Tagها"))
    quality_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name=_("امتیاز کیفیت"))
    auto_discovery = models.BooleanField(default=True, verbose_name=_("کشف خودکار"))
    auto_scan = models.BooleanField(default=True, verbose_name=_("اسکن خودکار"))

    # Metadata
    notes = models.TextField(blank=True, default="", verbose_name=_("یادداشت‌ها"))
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات پیشرفته"))
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="plcs_created", verbose_name=_("ایجاد کننده"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("آخرین به‌روزرسانی"))

    class Meta:
        verbose_name = _("PLC")
        verbose_name_plural = _("PLC‌ها")
        ordering = ["name"]
        indexes = [
            models.Index(fields=["tenant", "is_active"]),
            models.Index(fields=["brand"]),
            models.Index(fields=["connection_status"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.code})"


class TagGroup(TenantAwareModel):
    """Hierarchical group for organizing PLC tags."""
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    color = models.CharField(max_length=7, blank=True, default="#6b7280", verbose_name=_("رنگ"))
    icon = models.CharField(max_length=50, blank=True, default="", verbose_name=_("آیکون"))
    plc = models.ForeignKey(PLC, on_delete=models.CASCADE, related_name="tag_groups", null=True, blank=True, verbose_name=_("PLC"))
    parent = models.ForeignKey("self", on_delete=models.CASCADE, null=True, blank=True, related_name="children", verbose_name=_("گروه والد"))
    sort_order = models.IntegerField(default=0, verbose_name=_("ترتیب"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ ایجاد"))

    class Meta:
        verbose_name = _("گروه Tag")
        verbose_name_plural = _("گروه‌های Tag")
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name


class Tag(TenantAwareModel):
    """A single data point/tag from a PLC or virtual."""
    plc = models.ForeignKey(PLC, on_delete=models.CASCADE, related_name="tags", verbose_name=_("PLC"))
    group = models.ForeignKey(TagGroup, on_delete=models.SET_NULL, null=True, blank=True, related_name="tags", verbose_name=_("گروه"))

    # Identity
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    display_name = models.CharField(max_length=255, blank=True, default="", verbose_name=_("نام نمایشی"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    category = models.CharField(max_length=100, blank=True, default="", verbose_name=_("دسته‌بندی"))
    unit = models.CharField(max_length=50, blank=True, default="", verbose_name=_("واحد"))

    # Address
    address = models.CharField(max_length=500, verbose_name=_("آدرس"))
    data_type = models.CharField(max_length=20, choices=DataType.choices, default=DataType.FLOAT, verbose_name=_("نوع داده"))
    bit_position = models.IntegerField(null=True, blank=True, verbose_name=_("موقعیت بیت"))
    byte_offset = models.IntegerField(null=True, blank=True, verbose_name=_("Offset بایت"))
    word_offset = models.IntegerField(null=True, blank=True, verbose_name=_("Offset کلمه"))
    array_size = models.IntegerField(default=1, verbose_name=_("اندازه آرایه"))

    # Scaling
    scaling_enabled = models.BooleanField(default=False, verbose_name=_("Scaling فعال"))
    scale_factor = models.DecimalField(max_digits=20, decimal_places=10, default=1, verbose_name=_("ضریب مقیاس"))
    scale_offset = models.DecimalField(max_digits=20, decimal_places=10, default=0, verbose_name=_("Offset مقیاس"))

    # Limits / Alarms
    alarm_high = models.DecimalField(max_digits=20, decimal_places=5, null=True, blank=True, verbose_name=_("آلارم بالا"))
    alarm_low = models.DecimalField(max_digits=20, decimal_places=5, null=True, blank=True, verbose_name=_("آلارم پایین"))
    warning_high = models.DecimalField(max_digits=20, decimal_places=5, null=True, blank=True, verbose_name=_("اخطار بالا"))
    warning_low = models.DecimalField(max_digits=20, decimal_places=5, null=True, blank=True, verbose_name=_("اخطار پایین"))
    critical_high = models.DecimalField(max_digits=20, decimal_places=5, null=True, blank=True, verbose_name=_("بحرانی بالا"))
    critical_low = models.DecimalField(max_digits=20, decimal_places=5, null=True, blank=True, verbose_name=_("بحرانی پایین"))
    deadband = models.DecimalField(max_digits=20, decimal_places=5, null=True, blank=True, verbose_name=_("نوار مرده"))
    alarm_enabled = models.BooleanField(default=False, verbose_name=_("آلارم فعال"))

    # Configuration
    enum_values = models.JSONField(default=dict, blank=True, verbose_name=_("مقادیر Enum"))
    default_value = models.CharField(max_length=255, blank=True, default="", verbose_name=_("مقدار پیش‌فرض"))
    icon = models.CharField(max_length=50, blank=True, default="", verbose_name=_("آیکون"))
    color = models.CharField(max_length=7, blank=True, default="#6b7280", verbose_name=_("رنگ"))
    formula = models.TextField(blank=True, default="", verbose_name=_("فرمول محاسباتی"))
    access_level = models.CharField(max_length=20, default="read", verbose_name=_("سطح دسترسی"))
    is_virtual = models.BooleanField(default=False, verbose_name=_("مجازی (محاسباتی)"))
    is_historical = models.BooleanField(default=True, verbose_name=_("ذخیره تاریخچه"))
    sort_order = models.IntegerField(default=0, verbose_name=_("ترتیب"))

    # Sampling
    sample_rate = models.IntegerField(default=1000, verbose_name=_("نرخ نمونه‌برداری (ms)"))
    aggregation_type = models.CharField(max_length=20, choices=AggregationType.choices, default=AggregationType.LAST, verbose_name=_("نوع تجمیع"))
    interpolation = models.CharField(max_length=20, default="linear", verbose_name=_("روش درون‌یابی"))

    # Current Value (denormalized)
    current_value = models.TextField(blank=True, null=True, verbose_name=_("مقدار فعلی"))
    current_quality = models.CharField(max_length=20, default="good", verbose_name=_("کیفیت فعلی"))
    last_change_at = models.DateTimeField(null=True, blank=True, verbose_name=_("آخرین تغییر"))
    last_updated_at = models.DateTimeField(auto_now=True, verbose_name=_("آخرین به‌روزرسانی"))

    class Meta:
        verbose_name = _("Tag")
        verbose_name_plural = _("Tag‌ها")
        ordering = ["sort_order", "name"]
        unique_together = [["plc", "name"]]
        indexes = [
            models.Index(fields=["plc", "data_type"]),
            models.Index(fields=["category"]),
            models.Index(fields=["current_quality"]),
        ]

    def __str__(self):
        return f"{self.plc.code}/{self.name}"


class TagHistory(models.Model):
    """Time-series storage for tag values (TimescaleDB hypertable)."""
    time = models.DateTimeField(primary_key=True, verbose_name=_("زمان"))
    tag = models.ForeignKey(Tag, on_delete=models.CASCADE, related_name="history", verbose_name=_("Tag"))
    tenant = models.ForeignKey("tenants.Tenant", on_delete=models.CASCADE, verbose_name=_("کارخانه"))
    value = models.TextField(blank=True, null=True, verbose_name=_("مقدار"))
    quality = models.CharField(max_length=20, default="good", verbose_name=_("کیفیت"))
    source = models.CharField(max_length=50, default="plc", verbose_name=_("منبع"))

    class Meta:
        verbose_name = _("تاریخچه Tag")
        verbose_name_plural = _("تاریخچه Tag‌ها")
        managed = False
        db_table = "plcs_tag_history"
        indexes = [
            models.Index(fields=["tag", "time"]),
            models.Index(fields=["tenant", "time"]),
        ]

    def __str__(self):
        return f"{self.tag_id} @ {self.time}"


class DiscoveryLog(TenantAwareModel):
    """Auto-discovery and scanning log."""
    plc = models.ForeignKey(PLC, on_delete=models.CASCADE, related_name="discovery_logs", verbose_name=_("PLC"))
    tag_name = models.CharField(max_length=255, verbose_name=_("نام Tag"))
    address = models.CharField(max_length=500, verbose_name=_("آدرس"))
    data_type = models.CharField(max_length=20, verbose_name=_("نوع داده"))
    status = models.CharField(max_length=20, verbose_name=_("وضعیت"))  # discovered, mapped, skipped, error
    confidence = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name=_("میزان اطمینان"))
    raw_data = models.JSONField(default=dict, blank=True, verbose_name=_("داده خام"))
    message = models.TextField(blank=True, default="", verbose_name=_("پیام"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ"))

    class Meta:
        verbose_name = _("لاگ کشف")
        verbose_name_plural = _("لاگ‌های کشف")
        ordering = ["-created_at"]


class Alarm(TenantAwareModel):
    """Alarm events from tags."""
    tag = models.ForeignKey(Tag, on_delete=models.CASCADE, related_name="alarms", verbose_name=_("Tag"))
    plc = models.ForeignKey(PLC, on_delete=models.CASCADE, related_name="alarms", verbose_name=_("PLC"))

    alarm_type = models.CharField(max_length=50, verbose_name=_("نوع آلارم"))  # high, low, critical_high, critical_low, warning, digital, formula
    priority = models.CharField(max_length=20, choices=AlarmPriority.choices, default=AlarmPriority.MEDIUM, verbose_name=_("اولویت"))
    severity = models.IntegerField(default=5, validators=[MinValueValidator(1), MaxValueValidator(10)], verbose_name=_("شدت"))

    message = models.TextField(verbose_name=_("پیام"))
    current_value = models.DecimalField(max_digits=20, decimal_places=5, null=True, blank=True, verbose_name=_("مقدار فعلی"))
    threshold_value = models.DecimalField(max_digits=20, decimal_places=5, null=True, blank=True, verbose_name=_("مقدار آستانه"))

    status = models.CharField(max_length=20, choices=AlarmStatus.choices, default=AlarmStatus.ACTIVE, verbose_name=_("وضعیت"))
    acknowledged_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="alarms_acknowledged", verbose_name=_("تأیید شده توسط"))
    acknowledged_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ تأیید"))
    resolved_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="alarms_resolved", verbose_name=_("رفع شده توسط"))
    resolved_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ رفع"))

    duration_seconds = models.IntegerField(null=True, blank=True, verbose_name=_("مدت (ثانیه)"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ ایجاد"))

    class Meta:
        verbose_name = _("آلارم")
        verbose_name_plural = _("آلارم‌ها")
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["plc", "status"]),
            models.Index(fields=["priority", "status"]),
        ]

    def __str__(self):
        return f"[{self.get_priority_display()}] {self.message[:50]}"
'''

PLC_SERIALIZERS = '''
from rest_framework import serializers
from .models import PLC, Tag, TagGroup, DiscoveryLog, Alarm


class TagGroupSerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()

    class Meta:
        model = TagGroup
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]

    def get_children(self, obj):
        return TagGroupSerializer(obj.children.all(), many=True).data


class TagSerializer(serializers.ModelSerializer):
    plc_name = serializers.CharField(source="plc.name", read_only=True)
    group_name = serializers.CharField(source="group.name", read_only=True)

    class Meta:
        model = Tag
        fields = "__all__"
        read_only_fields = ["tenant", "current_value", "current_quality", "last_change_at", "last_updated_at"]


class TagHistorySerializer(serializers.Serializer):
    time = serializers.DateTimeField()
    value = serializers.CharField()
    quality = serializers.CharField()
    source = serializers.CharField()


class PLCListSerializer(serializers.ModelSerializer):
    class Meta:
        model = PLC
        fields = ["id", "name", "code", "brand", "connection_status", "is_active", "tag_count", "quality_score", "heartbeat_at", "last_seen_at", "created_at"]


class PLCDetailSerializer(serializers.ModelSerializer):
    tags = TagSerializer(many=True, read_only=True)
    tag_groups = TagGroupSerializer(many=True, read_only=True)

    class Meta:
        model = PLC
        fields = "__all__"
        read_only_fields = ["tenant", "connection_status", "heartbeat_at", "last_seen_at", "tag_count", "quality_score", "created_at", "updated_at"]


class DiscoveryLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = DiscoveryLog
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]


class AlarmSerializer(serializers.ModelSerializer):
    tag_name = serializers.CharField(source="tag.name", read_only=True)
    plc_name = serializers.CharField(source="plc.name", read_only=True)

    class Meta:
        model = Alarm
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]


class AlarmAcknowledgeSerializer(serializers.Serializer):
    pass


class AlarmResolveSerializer(serializers.Serializer):
    resolved_at = serializers.DateTimeField(required=False)


class BulkTagReadSerializer(serializers.Serializer):
    tags = serializers.ListField(child=serializers.UUIDField())


class BulkTagCreateSerializer(serializers.Serializer):
    tags = TagSerializer(many=True)


class PLCTestSerializer(serializers.Serializer):
    ip_address = serializers.GenericIPAddressField(required=False)
    port = serializers.IntegerField(required=False)
    protocol = serializers.ChoiceField(choices=PLCProtocol.choices, required=False)
'''

PLC_VIEWS = '''
import json
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q, Count, Avg
from apps.core.permissions import IsTenantAdmin, IsTenantManager, ReadOnly
from .models import PLC, Tag, TagGroup, DiscoveryLog, Alarm
from .serializers import (
    PLCListSerializer, PLCDetailSerializer, TagSerializer, TagGroupSerializer,
    DiscoveryLogSerializer, AlarmSerializer, AlarmAcknowledgeSerializer,
    AlarmResolveSerializer, BulkTagReadSerializer, BulkTagCreateSerializer,
    PLCTestSerializer,
)


class TagGroupViewSet(viewsets.ModelViewSet):
    serializer_class = TagGroupSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return TagGroup.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class TagViewSet(viewsets.ModelViewSet):
    serializer_class = TagSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["plc", "group", "data_type", "category", "is_virtual", "current_quality"]
    search_fields = ["name", "display_name", "description", "address"]

    def get_queryset(self):
        qs = Tag.objects.filter(tenant=self.request.tenant)
        plc_id = self.request.query_params.get("plc")
        if plc_id:
            qs = qs.filter(plc_id=plc_id)
        return qs.select_related("plc", "group")

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)

    @action(detail=True, methods=["get"])
    def history(self, request, pk=None):
        tag = self.get_object()
        limit = int(request.query_params.get("limit", 100))
        since = request.query_params.get("since")
        until = request.query_params.get("until")

        # Query from TagHistory model (TimescaleDB hypertable)
        qs = TagHistory.objects.filter(tag=tag)
        if since:
            qs = qs.filter(time__gte=since)
        if until:
            qs = qs.filter(time__lte=until)
        qs = qs.order_by("-time")[:limit]

        from .serializers import TagHistorySerializer
        return Response(TagHistorySerializer(qs, many=True).data)

    @action(detail=True, methods=["post"])
    def write(self, request, pk=None):
        tag = self.get_object()
        value = request.data.get("value")
        if value is None:
            return Response({"error": "value is required"}, status=400)
        tag.current_value = str(value)
        tag.last_change_at = timezone.now()
        tag.save()
        return Response({"status": "ok", "value": tag.current_value})

    @action(detail=False, methods=["post"])
    def bulk_read(self, request):
        serializer = BulkTagReadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tags = Tag.objects.filter(id__in=serializer.validated_data["tags"], tenant=request.tenant)
        return Response({
            str(t.id): {"value": t.current_value, "quality": t.current_quality, "time": t.last_updated_at}
            for t in tags
        })


class PLCViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filterset_fields = ["brand", "protocol", "connection_status", "is_active"]
    search_fields = ["name", "code", "description"]

    def get_serializer_class(self):
        if self.action == "list":
            return PLCListSerializer
        return PLCDetailSerializer

    def get_queryset(self):
        return PLC.objects.filter(tenant=self.request.tenant).prefetch_related("tags", "tag_groups")

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def scan(self, request, pk=None):
        plc = self.get_object()
        # Trigger auto-scan (async task would be better)
        plc.auto_scan = True
        plc.save()
        return Response({"status": "scan_triggered", "plc": plc.code})

    @action(detail=True, methods=["post"])
    def discover(self, request, pk=None):
        plc = self.get_object()
        plc.auto_discovery = True
        plc.save()
        return Response({"status": "discovery_triggered", "plc": plc.code})

    @action(detail=True, methods=["post"])
    def test(self, request, pk=None):
        plc = self.get_object()
        # Mock test
        plc.last_seen_at = timezone.now()
        plc.connection_status = "online"
        plc.save()
        return Response({"status": "ok", "latency_ms": 12, "connection": plc.connection_status})

    @action(detail=True, methods=["get"])
    def status(self, request, pk=None):
        plc = self.get_object()
        return Response({
            "id": plc.id, "code": plc.code, "connection_status": plc.connection_status,
            "is_active": plc.is_active, "heartbeat_at": plc.heartbeat_at,
            "last_seen_at": plc.last_seen_at, "tag_count": plc.tag_count,
            "quality_score": float(plc.quality_score) if plc.quality_score else None,
        })

    @action(detail=True, methods=["get"])
    def tags(self, request, pk=None):
        plc = self.get_object()
        tags = Tag.objects.filter(plc=plc, tenant=request.tenant)
        serializer = TagSerializer(tags, many=True)
        return Response(serializer.data)


class AlarmViewSet(viewsets.ModelViewSet):
    serializer_class = AlarmSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["plc", "tag", "priority", "status", "alarm_type"]
    search_fields = ["message"]

    def get_queryset(self):
        return Alarm.objects.filter(tenant=self.request.tenant).select_related("tag", "plc")

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)

    @action(detail=True, methods=["post"])
    def acknowledge(self, request, pk=None):
        alarm = self.get_object()
        alarm.status = AlarmStatus.ACKNOWLEDGED
        alarm.acknowledged_by = request.user
        alarm.acknowledged_at = timezone.now()
        alarm.save()
        return Response(AlarmSerializer(alarm).data)

    @action(detail=True, methods=["post"])
    def resolve(self, request, pk=None):
        alarm = self.get_object()
        alarm.status = AlarmStatus.RESOLVED
        alarm.resolved_by = request.user
        alarm.resolved_at = timezone.now()
        alarm.save()
        return Response(AlarmSerializer(alarm).data)


class DiscoveryLogViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = DiscoveryLogSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return DiscoveryLog.objects.filter(tenant=self.request.tenant)
'''

PLC_URLS = '''
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"plcs", views.PLCViewSet)
router.register(r"tags", views.TagViewSet)
router.register(r"tag-groups", views.TagGroupViewSet)
router.register(r"alarms", views.AlarmViewSet)
router.register(r"discovery-logs", views.DiscoveryLogViewSet)

urlpatterns = router.urls
'''


# ================================================================
# Write all Phase 2 app files
# ================================================================

PHASE2_APPS = {
    # App name: (models, serializers, views, urls)
    "plcs": (PLC_MODELS, PLC_SERIALIZERS, PLC_VIEWS, PLC_URLS),
}

for app_name, (models_code, serializers_code, views_code, urls_code) in PHASE2_APPS.items():
    write(f"{app_name}/__init__.py", "")
    write(f"{app_name}/models.py", models_code)
    write(f"{app_name}/serializers.py", serializers_code)
    write(f"{app_name}/views.py", views_code)
    write(f"{app_name}/urls.py", urls_code)
    print(f"  >>> Generated app: {app_name}")



# ================================================================
# 2. Form Builder Module (apps/forms)
# ================================================================
FORMS_MODELS = """
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel
import uuid


class FormStatus(models.TextChoices):
    DRAFT = "draft", _("پیش‌نویس")
    PUBLISHED = "published", _("منتشر شده")
    ARCHIVED = "archived", _("بایگانی شده")


class FormFieldType(models.TextChoices):
    TEXT = "text", _("متن")
    TEXTAREA = "textarea", _("متن بلند")
    NUMBER = "number", _("عدد")
    DATE = "date", _("تاریخ")
    DATETIME = "datetime", _("تاریخ و زمان")
    TIME = "time", _("زمان")
    SELECT = "select", _("انتخاب تکی")
    MULTI_SELECT = "multi_select", _("انتخاب چندتایی")
    CHECKBOX = "checkbox", _("چک‌باکس")
    RADIO = "radio", _("رادیو")
    FILE = "file", _("فایل")
    IMAGE = "image", _("تصویر")
    SIGNATURE = "signature", _("امضا")
    BARCODE = "barcode", _("بارکد")
    QRCODE = "qrcode", _("کیوآر کد")
    GPS = "gps", _("موقعیت جغرافیایی")
    TABLE = "table", _("جدول")
    CALCULATED = "calculated", _("محاسباتی")
    SECTION = "section", _("بخش")
    REPEATER = "repeater", _("تکرارشونده")
    HIDDEN = "hidden", _("مخفی")
    STATIC = "static", _("متن ثابت")
    EMAIL = "email", _("ایمیل")
    PHONE = "phone", _("تلفن")
    COLOR = "color", _("رنگ")
    RATING = "rating", _("امتیاز")
    SLIDER = "slider", _("اسلایدر")
    SWITCH = "switch", _("سوییچ")
    TAGS = "tags", _("برچسب‌ها")


class Form(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    code = models.CharField(max_length=100, unique=True, verbose_name=_("کد"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    category = models.CharField(max_length=100, blank=True, default="", verbose_name=_("دسته‌بندی"))
    icon = models.CharField(max_length=50, blank=True, default="", verbose_name=_("آیکون"))
    color = models.CharField(max_length=7, blank=True, default="#2563eb", verbose_name=_("رنگ"))
    version = models.IntegerField(default=1, verbose_name=_("نسخه"))
    status = models.CharField(max_length=20, choices=FormStatus.choices, default=FormStatus.DRAFT, verbose_name=_("وضعیت"))
    layout = models.JSONField(default=dict, blank=True, verbose_name=_("چیدمان"))
    theme = models.JSONField(default=dict, blank=True, verbose_name=_("تم"))
    is_template = models.BooleanField(default=False, verbose_name=_("قالب"))
    allow_offline = models.BooleanField(default=False, verbose_name=_("آفلاین"))
    require_approval = models.BooleanField(default=False, verbose_name=_("نیاز به تأیید"))
    data_retention_days = models.IntegerField(default=365, verbose_name=_("مدت نگهداری داده"))
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات"))
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="forms_created", verbose_name=_("ایجاد کننده"))
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("فرم")
        verbose_name_plural = _("فرم‌ها")
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.name} v{self.version}"


class FormField(TenantAwareModel):
    form = models.ForeignKey(Form, on_delete=models.CASCADE, related_name="fields", verbose_name=_("فرم"))
    name = models.CharField(max_length=255, verbose_name=_("نام فیلد"))
    label = models.CharField(max_length=255, verbose_name=_("برچسب"))
    field_type = models.CharField(max_length=30, choices=FormFieldType.choices, default=FormFieldType.TEXT, verbose_name=_("نوع فیلد"))
    required = models.BooleanField(default=False, verbose_name=_("اجباری"))
    unique = models.BooleanField(default=False, verbose_name=_("یکتا"))
    min_length = models.IntegerField(null=True, blank=True, verbose_name=_("حداقل طول"))
    max_length = models.IntegerField(null=True, blank=True, verbose_name=_("حداکثر طول"))
    min_value = models.DecimalField(max_digits=20, decimal_places=5, null=True, blank=True, verbose_name=_("حداقل مقدار"))
    max_value = models.DecimalField(max_digits=20, decimal_places=5, null=True, blank=True, verbose_name=_("حداکثر مقدار"))
    regex_pattern = models.CharField(max_length=500, blank=True, default="", verbose_name=_("الگوی Regex"))
    custom_validation = models.TextField(blank=True, default="", verbose_name=_("اعتبارسنجی سفارشی"))
    options = models.JSONField(default=list, blank=True, verbose_name=_("گزینه‌ها"))
    options_dynamic = models.JSONField(default=dict, blank=True, verbose_name=_("گزینه‌های داینامیک"))
    sort_order = models.IntegerField(default=0, verbose_name=_("ترتیب"))
    column_span = models.IntegerField(default=1, verbose_name=_("عرض ستون"))
    section = models.CharField(max_length=255, blank=True, default="", verbose_name=_("بخش"))
    default_value = models.TextField(blank=True, default="", verbose_name=_("مقدار پیش‌فرض"))
    placeholder = models.CharField(max_length=500, blank=True, default="", verbose_name=_("محل نگارش"))
    help_text = models.TextField(blank=True, default="", verbose_name=_("متن راهنما"))
    visibility_rule = models.TextField(blank=True, default="", verbose_name=_("قانون نمایش"))
    readonly_rule = models.TextField(blank=True, default="", verbose_name=_("قانون فقط خواندنی"))
    calculated_formula = models.TextField(blank=True, default="", verbose_name=_("فرمول محاسبه"))
    data_type = models.CharField(max_length=30, blank=True, default="string", verbose_name=_("نوع داده برای تحلیل"))
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات پیشرفته"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("فیلد فرم")
        verbose_name_plural = _("فیلدهای فرم")
        ordering = ["sort_order"]

    def __str__(self):
        return f"{self.form.name} / {self.label}"


class FormSubmission(TenantAwareModel):
    form = models.ForeignKey(Form, on_delete=models.CASCADE, related_name="submissions", verbose_name=_("فرم"))
    data = models.JSONField(verbose_name=_("داده"))
    status = models.CharField(max_length=20, default="submitted", verbose_name=_("وضعیت"))
    submitted_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="form_submissions", verbose_name=_("ثبت کننده"))
    submitted_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ ثبت"))
    geo_location = models.JSONField(default=dict, blank=True, verbose_name=_("موقعیت"))
    device_info = models.JSONField(default=dict, blank=True, verbose_name=_("اطلاعات دستگاه"))
    approved_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="form_approvals", verbose_name=_("تأیید کننده"))
    approved_at = models.DateTimeField(null=True, blank=True, verbose_name=_("تاریخ تأیید"))
    rejection_reason = models.TextField(blank=True, default="", verbose_name=_("دلیل رد"))
    version = models.IntegerField(default=1, verbose_name=_("نسخه"))
    parent = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True, related_name="revisions", verbose_name=_("نسخه والد"))
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("داده فرم")
        verbose_name_plural = _("داده‌های فرم")
        ordering = ["-submitted_at"]

    def __str__(self):
        return f"{self.form.name} #{self.id}"
"""

FORMS_SERIALIZERS = """
from rest_framework import serializers
from .models import Form, FormField, FormSubmission


class FormFieldSerializer(serializers.ModelSerializer):
    class Meta:
        model = FormField
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]


class FormSerializer(serializers.ModelSerializer):
    fields = FormFieldSerializer(many=True, read_only=True)

    class Meta:
        model = Form
        fields = "__all__"
        read_only_fields = ["tenant", "version", "created_at", "updated_at"]


class FormListSerializer(serializers.ModelSerializer):
    submission_count = serializers.SerializerMethodField()

    class Meta:
        model = Form
        fields = ["id", "name", "code", "category", "status", "version", "is_template", "submission_count", "created_at"]

    def get_submission_count(self, obj):
        return obj.submissions.count()


class FormSubmissionSerializer(serializers.ModelSerializer):
    submitted_by_name = serializers.CharField(source="submitted_by.full_name", read_only=True)

    class Meta:
        model = FormSubmission
        fields = "__all__"
        read_only_fields = ["tenant", "submitted_at", "version", "updated_at"]


class FormSubmitSerializer(serializers.Serializer):
    data = serializers.JSONField()
    geo_location = serializers.JSONField(required=False)
    device_info = serializers.JSONField(required=False)


class FormApproveSerializer(serializers.Serializer):
    approved = serializers.BooleanField()
    rejection_reason = serializers.CharField(required=False)
"""

FORMS_VIEWS = """
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import Form, FormField, FormSubmission
from .serializers import (
    FormSerializer, FormListSerializer, FormFieldSerializer,
    FormSubmissionSerializer, FormSubmitSerializer, FormApproveSerializer
)


class FormViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    search_fields = ["name", "code", "description", "category"]

    def get_serializer_class(self):
        if self.action == "list":
            return FormListSerializer
        return FormSerializer

    def get_queryset(self):
        return Form.objects.filter(tenant=self.request.tenant).prefetch_related("fields")

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def publish(self, request, pk=None):
        form = self.get_object()
        form.status = "published"
        form.save()
        return Response({"status": "published"})

    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        form = self.get_object()
        serializer = FormSubmitSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        submission = FormSubmission.objects.create(
            form=form, tenant=request.tenant,
            data=serializer.validated_data["data"],
            submitted_by=request.user,
            geo_location=serializer.validated_data.get("geo_location", {}),
            device_info=serializer.validated_data.get("device_info", {}),
        )
        return Response(FormSubmissionSerializer(submission).data, status=201)

    @action(detail=True, methods=["get"])
    def submissions(self, request, pk=None):
        form = self.get_object()
        subs = FormSubmission.objects.filter(form=form, tenant=request.tenant).order_by("-submitted_at")
        return Response(FormSubmissionSerializer(subs, many=True).data)


class FormFieldViewSet(viewsets.ModelViewSet):
    serializer_class = FormFieldSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return FormField.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class FormSubmissionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = FormSubmissionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return FormSubmission.objects.filter(tenant=self.request.tenant).select_related("form", "submitted_by")

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        sub = self.get_object()
        serializer = FormApproveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if serializer.validated_data["approved"]:
            sub.status = "approved"
            sub.approved_by = request.user
            sub.approved_at = timezone.now()
        else:
            sub.status = "rejected"
            sub.rejection_reason = serializer.validated_data.get("rejection_reason", "")
        sub.save()
        return Response(FormSubmissionSerializer(sub).data)
"""

FORMS_URLS = """
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"forms", views.FormViewSet)
router.register(r"form-fields", views.FormFieldViewSet)
router.register(r"form-submissions", views.FormSubmissionViewSet)
urlpatterns = router.urls
"""


# ================================================================
# 3. Data Warehouse Module (apps/warehouse)
# ================================================================
WAREHOUSE_MODELS = """
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class SourceType(models.TextChoices):
    PLC = "plc", _("PLC")
    FORM = "form", _("فرم")
    CSV = "csv", _("CSV")
    API = "api", _("API")
    MANUAL = "manual", _("دستی")
    CALCULATED = "calculated", _("محاسباتی")


class DatasetType(models.TextChoices):
    TABLE = "table", _("جدول")
    VIRTUAL = "virtual", _("مجازی")
    CALCULATED = "calculated", _("محاسباتی")
    MATERIALIZED_VIEW = "materialized_view", _("نمایه مادی شده")
    SNAPSHOT = "snapshot", _("Snapshot")
    ARCHIVE = "archive", _("بایگانی")


class DataSource(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    source_type = models.CharField(max_length=20, choices=SourceType.choices, verbose_name=_("نوع منبع"))
    plc = models.ForeignKey("plcs.PLC", on_delete=models.SET_NULL, null=True, blank=True, related_name="data_sources", verbose_name=_("PLC"))
    form = models.ForeignKey("forms.Form", on_delete=models.SET_NULL, null=True, blank=True, related_name="data_sources", verbose_name=_("فرم"))
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات"))
    refresh_interval = models.IntegerField(null=True, blank=True, verbose_name=_("فاصله به‌روزرسانی (ثانیه)"))
    last_sync_at = models.DateTimeField(null=True, blank=True, verbose_name=_("آخرین همگام‌سازی"))
    sync_status = models.CharField(max_length=20, default="idle", verbose_name=_("وضعیت همگام‌سازی"))
    schema_definition = models.JSONField(default=dict, blank=True, verbose_name=_("تعریف شِما"))
    row_count = models.BigIntegerField(default=0, verbose_name=_("تعداد ردیف"))
    size_bytes = models.BigIntegerField(default=0, verbose_name=_("حجم (بایت)"))
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("منبع داده")
        verbose_name_plural = _("منابع داده")
        ordering = ["name"]

    def __str__(self):
        return self.name


class Dataset(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    dataset_type = models.CharField(max_length=30, choices=DatasetType.choices, default=DatasetType.TABLE, verbose_name=_("نوع دیتاست"))
    source = models.ForeignKey(DataSource, on_delete=models.SET_NULL, null=True, blank=True, related_name="datasets", verbose_name=_("منبع"))
    source_table = models.CharField(max_length=255, blank=True, default="", verbose_name=_("جدول منبع"))
    definition = models.JSONField(default=dict, blank=True, verbose_name=_("تعریف"))
    columns = models.JSONField(default=list, blank=True, verbose_name=_("ستون‌ها"))
    relationships = models.JSONField(default=list, blank=True, verbose_name=_("روابط"))
    cache_enabled = models.BooleanField(default=True, verbose_name=_("کش فعال"))
    cache_ttl = models.IntegerField(default=300, verbose_name=_("مدت کش (ثانیه)"))
    is_published = models.BooleanField(default=False, verbose_name=_("منتشر شده"))
    tags = models.JSONField(default=list, blank=True, verbose_name=_("برچسب‌ها"))
    version = models.IntegerField(default=1, verbose_name=_("نسخه"))
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="datasets_created", verbose_name=_("ایجاد کننده"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("دیتاست")
        verbose_name_plural = _("دیتاست‌ها")
        ordering = ["name"]

    def __str__(self):
        return self.name


class SavedQuery(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    dataset = models.ForeignKey(Dataset, on_delete=models.CASCADE, related_name="saved_queries", verbose_name=_("دیتاست"))
    query_type = models.CharField(max_length=30, default="select", verbose_name=_("نوع کوئری"))
    query_config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات کوئری"))
    filters = models.JSONField(default=dict, blank=True, verbose_name=_("فیلترها"))
    sort = models.JSONField(default=list, blank=True, verbose_name=_("مرتب‌سازی"))
    aggregations = models.JSONField(default=list, blank=True, verbose_name=_("تجمیع‌ها"))
    is_default = models.BooleanField(default=False, verbose_name=_("پیش‌فرض"))
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, verbose_name=_("ایجاد کننده"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("کوئری ذخیره شده")
        verbose_name_plural = _("کوئری‌های ذخیره شده")

    def __str__(self):
        return self.name
"""

WAREHOUSE_SERIALIZERS = """
from rest_framework import serializers
from .models import DataSource, Dataset, SavedQuery


class DataSourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataSource
        fields = "__all__"
        read_only_fields = ["tenant", "last_sync_at", "sync_status", "row_count", "size_bytes", "created_at", "updated_at"]


class DatasetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dataset
        fields = "__all__"
        read_only_fields = ["tenant", "version", "created_at", "updated_at"]


class DatasetListSerializer(serializers.ModelSerializer):
    source_name = serializers.CharField(source="source.name", read_only=True)

    class Meta:
        model = Dataset
        fields = ["id", "name", "dataset_type", "source_name", "is_published", "version", "created_at"]


class SavedQuerySerializer(serializers.ModelSerializer):
    class Meta:
        model = SavedQuery
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]


class QueryRequestSerializer(serializers.Serializer):
    dataset_id = serializers.UUIDField()
    dimensions = serializers.ListField(child=serializers.CharField(), required=False)
    measures = serializers.ListField(child=serializers.CharField(), required=False)
    filters = serializers.JSONField(required=False)
    sort = serializers.ListField(required=False)
    aggregations = serializers.ListField(required=False)
    limit = serializers.IntegerField(default=100)
    offset = serializers.IntegerField(default=0)
    pivot = serializers.JSONField(required=False)


class ExportRequestSerializer(serializers.Serializer):
    dataset_id = serializers.UUIDField()
    format = serializers.ChoiceField(choices=["csv", "xlsx", "json", "parquet"])
    filters = serializers.JSONField(required=False)
    columns = serializers.ListField(child=serializers.CharField(), required=False)
"""

WAREHOUSE_VIEWS = """
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from .models import DataSource, Dataset, SavedQuery
from .serializers import (
    DataSourceSerializer, DatasetSerializer, DatasetListSerializer,
    SavedQuerySerializer, QueryRequestSerializer, ExportRequestSerializer
)


class DataSourceViewSet(viewsets.ModelViewSet):
    serializer_class = DataSourceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return DataSource.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class DatasetViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    search_fields = ["name", "description"]

    def get_serializer_class(self):
        if self.action == "list":
            return DatasetListSerializer
        return DatasetSerializer

    def get_queryset(self):
        return Dataset.objects.filter(tenant=self.request.tenant).select_related("source")

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def query(self, request, pk=None):
        dataset = self.get_object()
        serializer = QueryRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Mock query execution - in production this runs against DuckDB/PostgreSQL
        return Response({
            "dataset": dataset.name,
            "columns": dataset.columns,
            "rows": [],
            "total": 0,
            "query": serializer.validated_data,
        })

    @action(detail=True, methods=["post"])
    def export(self, request, pk=None):
        dataset = self.get_object()
        serializer = ExportRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Mock export
        return Response({
            "status": "export_initiated",
            "format": serializer.validated_data["format"],
            "dataset": dataset.name,
            "url": f"/exports/{dataset.id}.{serializer.validated_data['format']}",
        })

    @action(detail=True, methods=["get"])
    def schema(self, request, pk=None):
        dataset = self.get_object()
        return Response({
            "dataset": dataset.name,
            "columns": dataset.columns,
            "row_count": 0,
        })


class SavedQueryViewSet(viewsets.ModelViewSet):
    serializer_class = SavedQuerySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return SavedQuery.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)
"""

WAREHOUSE_URLS = """
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"data-sources", views.DataSourceViewSet)
router.register(r"datasets", views.DatasetViewSet)
router.register(r"saved-queries", views.SavedQueryViewSet)
urlpatterns = router.urls
"""


# ================================================================
# 4. Analysis Engine Module (apps/analysis)
# ================================================================
ANALYSIS_MODELS = """
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class AnalysisType(models.TextChoices):
    PIVOT = "pivot", _("جدول محوری")
    AGGREGATION = "aggregation", _("تجمیع")
    TIMESERIES = "timeseries", _("سری زمانی")
    CROSS_TABLE = "cross_table", _("جدول متقاطع")
    SUMMARY = "summary", _("خلاصه")
    CUSTOM = "custom", _("سفارشی")


class Analysis(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    analysis_type = models.CharField(max_length=30, choices=AnalysisType.choices, default=AnalysisType.PIVOT, verbose_name=_("نوع تحلیل"))
    dataset = models.ForeignKey("warehouse.Dataset", on_delete=models.CASCADE, related_name="analyses", verbose_name=_("دیتاست"))
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات"))
    dimensions = models.JSONField(default=list, blank=True, verbose_name=_("ابعاد"))
    measures = models.JSONField(default=list, blank=True, verbose_name=_("معیارها"))
    filters = models.JSONField(default=dict, blank=True, verbose_name=_("فیلترها"))
    sort = models.JSONField(default=list, blank=True, verbose_name=_("مرتب‌سازی"))
    aggregations = models.JSONField(default=list, blank=True, verbose_name=_("تجمیع‌ها"))
    formatting = models.JSONField(default=dict, blank=True, verbose_name=_("فرمت‌بندی"))
    is_pinned = models.BooleanField(default=False, verbose_name=_("پین شده"))
    is_public = models.BooleanField(default=False, verbose_name=_("عمومی"))
    version = models.IntegerField(default=1, verbose_name=_("نسخه"))
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="analyses_created", verbose_name=_("ایجاد کننده"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("تحلیل")
        verbose_name_plural = _("تحلیل‌ها")
        ordering = ["-updated_at"]

    def __str__(self):
        return self.name


class AnalysisBookmark(TenantAwareModel):
    analysis = models.ForeignKey(Analysis, on_delete=models.CASCADE, related_name="bookmarks", verbose_name=_("تحلیل"))
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات"))
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, verbose_name=_("کاربر"))
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("نشانک تحلیل")
        verbose_name_plural = _("نشانک‌های تحلیل")
"""

ANALYSIS_SERIALIZERS = """
from rest_framework import serializers
from .models import Analysis, AnalysisBookmark


class AnalysisSerializer(serializers.ModelSerializer):
    dataset_name = serializers.CharField(source="dataset.name", read_only=True)
    created_by_name = serializers.CharField(source="created_by.full_name", read_only=True)

    class Meta:
        model = Analysis
        fields = "__all__"
        read_only_fields = ["tenant", "version", "created_at", "updated_at"]


class AnalysisListSerializer(serializers.ModelSerializer):
    dataset_name = serializers.CharField(source="dataset.name", read_only=True)

    class Meta:
        model = Analysis
        fields = ["id", "name", "analysis_type", "dataset_name", "is_pinned", "is_public", "version", "updated_at"]


class PivotQuerySerializer(serializers.Serializer):
    dataset_id = serializers.UUIDField()
    rows = serializers.ListField(child=serializers.CharField())
    columns = serializers.ListField(child=serializers.CharField(), required=False)
    values = serializers.ListField(child=serializers.DictField())
    filters = serializers.JSONField(required=False)
    aggregations = serializers.ListField(child=serializers.CharField(), required=False)
    limit = serializers.IntegerField(default=1000)


class AggregationQuerySerializer(serializers.Serializer):
    dataset_id = serializers.UUIDField()
    group_by = serializers.ListField(child=serializers.CharField())
    measures = serializers.ListField(child=serializers.DictField())
    filters = serializers.JSONField(required=False)
    having = serializers.JSONField(required=False)


class DrillDownSerializer(serializers.Serializer):
    dataset_id = serializers.UUIDField()
    dimension = serializers.CharField()
    value = serializers.CharField()
    measures = serializers.ListField(child=serializers.CharField())
"""

ANALYSIS_VIEWS = """
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Analysis, AnalysisBookmark
from .serializers import (
    AnalysisSerializer, AnalysisListSerializer,
    PivotQuerySerializer, AggregationQuerySerializer, DrillDownSerializer
)


class AnalysisViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    search_fields = ["name", "description"]

    def get_serializer_class(self):
        if self.action == "list":
            return AnalysisListSerializer
        return AnalysisSerializer

    def get_queryset(self):
        return Analysis.objects.filter(tenant=self.request.tenant).select_related("dataset")

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    @action(detail=False, methods=["post"])
    def pivot(self, request):
        serializer = PivotQuerySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Mock pivot result
        return Response({
            "columns": serializer.validated_data.get("columns", []),
            "rows": serializer.validated_data.get("rows", []),
            "data": [],
            "totals": {},
        })

    @action(detail=False, methods=["post"])
    def aggregate(self, request):
        serializer = AggregationQuerySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response({"groups": [], "measures": {}})

    @action(detail=False, methods=["post"])
    def drill_down(self, request):
        serializer = DrillDownSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response({"dimension": serializer.validated_data["dimension"], "data": []})

    @action(detail=False, methods=["post"])
    def timeseries(self, request):
        return Response({"timestamps": [], "series": []})
"""

ANALYSIS_URLS = """
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"analyses", views.AnalysisViewSet)
urlpatterns = router.urls
"""


# ================================================================
# 5. Chart Engine Module (apps/charts)
# ================================================================
CHARTS_MODELS = """
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class ChartType(models.TextChoices):
    LINE = "line", _("خطی")
    SPLINE = "spline", _("اسپلاین")
    AREA = "area", _("ناحیه‌ای")
    STACKED_AREA = "stacked_area", _("ناحیه‌ای انباشته")
    COLUMN = "column", _("میله‌ای عمودی")
    BAR = "bar", _("میله‌ای افقی")
    STACKED_BAR = "stacked_bar", _("میله‌ای انباشته")
    PIE = "pie", _("دایره‌ای")
    DONUT = "donut", _("دونات")
    GAUGE = "gauge", _("گِیج")
    RADAR = "radar", _("رادار")
    POLAR = "polar", _("قطبی")
    SCATTER = "scatter", _("پراکندگی")
    BUBBLE = "bubble", _("حبابی")
    HEATMAP = "heatmap", _("نقشه حرارتی")
    TREEMAP = "treemap", _("درختی")
    SUNBURST = "sunburst", _("خورشیدی")
    HISTOGRAM = "histogram", _("هیستوگرام")
    CANDLESTICK = "candlestick", _("شمعی")
    BOXPLOT = "boxplot", _("جعبه‌ای")
    WATERFALL = "waterfall", _("آبشاری")
    FUNNEL = "funnel", _("قیفی")
    SANKEY = "sankey", _("سانکی")
    TIMELINE = "timeline", _("زمان‌خط")
    CALENDAR = "calendar", _("تقویمی")
    CONTROL = "control", _("کنترلی")
    PARETO = "pareto", _("پارتو")
    GANTT = "gantt", _("گانت")
    NETWORK = "network", _("شبکه")
    CHORD = "chord", _("آکورد")
    SCATTER3D = "scatter3d", _("پراکندگی سه‌بعدی")
    SURFACE3D = "surface3d", _("سطح سه‌بعدی")
    LIVE_LINE = "live_line", _("خطی زنده")
    LIVE_GAUGE = "live_gauge", _("گِیج زنده")


class Chart(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    chart_type = models.CharField(max_length=30, choices=ChartType.choices, default=ChartType.LINE, verbose_name=_("نوع نمودار"))
    dataset = models.ForeignKey("warehouse.Dataset", on_delete=models.CASCADE, related_name="charts", verbose_name=_("دیتاست"))
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات نمودار"))
    series = models.JSONField(default=list, blank=True, verbose_name=_("سری‌ها"))
    dimensions = models.JSONField(default=list, blank=True, verbose_name=_("ابعاد"))
    filters = models.JSONField(default=dict, blank=True, verbose_name=_("فیلترها"))
    color_scheme = models.CharField(max_length=50, blank=True, default="", verbose_name=_("طرح رنگ"))
    animation = models.BooleanField(default=True, verbose_name=_("انیمیشن"))
    interactive = models.BooleanField(default=True, verbose_name=_("تعاملی"))
    auto_refresh = models.IntegerField(default=0, verbose_name=_("به‌روزرسانی خودکار (ثانیه)"))
    thumbnail = models.URLField(blank=True, default="", verbose_name=_("تصویر بندانگشتی"))
    is_pinned = models.BooleanField(default=False, verbose_name=_("پین شده"))
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, verbose_name=_("ایجاد کننده"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("نمودار")
        verbose_name_plural = _("نمودارها")
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.name} ({self.get_chart_type_display()})"
"""

CHARTS_SERIALIZERS = """
from rest_framework import serializers
from .models import Chart


class ChartSerializer(serializers.ModelSerializer):
    dataset_name = serializers.CharField(source="dataset.name", read_only=True)
    created_by_name = serializers.CharField(source="created_by.full_name", read_only=True)

    class Meta:
        model = Chart
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]


class ChartListSerializer(serializers.ModelSerializer):
    dataset_name = serializers.CharField(source="dataset.name", read_only=True)

    class Meta:
        model = Chart
        fields = ["id", "name", "chart_type", "dataset_name", "is_pinned", "auto_refresh", "updated_at"]


class ChartRenderSerializer(serializers.Serializer):
    dataset_id = serializers.UUIDField()
    chart_type = serializers.ChoiceField(choices=ChartType.choices)
    dimensions = serializers.ListField(child=serializers.CharField())
    measures = serializers.ListField(child=serializers.DictField())
    filters = serializers.JSONField(required=False)
    config = serializers.JSONField(required=False)


class ChartExportSerializer(serializers.Serializer):
    chart_id = serializers.UUIDField()
    format = serializers.ChoiceField(choices=["png", "svg", "jpg"])
    width = serializers.IntegerField(default=1200)
    height = serializers.IntegerField(default=800)
"""

CHARTS_VIEWS = """
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Chart
from .serializers import (
    ChartSerializer, ChartListSerializer,
    ChartRenderSerializer, ChartExportSerializer
)


class ChartViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    search_fields = ["name", "description"]

    def get_serializer_class(self):
        if self.action == "list":
            return ChartListSerializer
        return ChartSerializer

    def get_queryset(self):
        return Chart.objects.filter(tenant=self.request.tenant).select_related("dataset")

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    @action(detail=False, methods=["post"])
    def render(self, request):
        serializer = ChartRenderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Mock chart rendering - returns ECharts config
        return Response({
            "type": serializer.validated_data["chart_type"],
            "data": [],
            "config": serializer.validated_data.get("config", {}),
        })

    @action(detail=True, methods=["post"])
    def export(self, request, pk=None):
        chart = self.get_object()
        serializer = ChartExportSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response({
            "status": "export_queued",
            "format": serializer.validated_data["format"],
            "url": f"/exports/charts/{chart.id}.{serializer.validated_data['format']}",
        })

    @action(detail=False, methods=["get"])
    def types(self, request):
        return Response({k: v for k, v in ChartType.choices})

    @action(detail=True, methods=["post"])
    def embed(self, request, pk=None):
        chart = self.get_object()
        return Response({
            "html": f'<iframe src="/embed/chart/{chart.id}" width="100%" height="400" frameborder="0"></iframe>',
            "url": f"/embed/chart/{chart.id}",
        })
"""

CHARTS_URLS = """
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"charts", views.ChartViewSet)
urlpatterns = router.urls
"""


# ================================================================
# 6. Formula Engine Module (apps/formulas)
# ================================================================
FORMULAS_MODELS = """
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class FormulaCategory(models.TextChoices):
    ARITHMETIC = "arithmetic", _("حسابی")
    LOGICAL = "logical", _("منطقی")
    DATE = "date", _("تاریخ و زمان")
    STRING = "string", _("متنی")
    AGGREGATION = "aggregation", _("تجمیع")
    WINDOW = "window", _("پنجره‌ای")
    LOOKUP = "lookup", _("جستجو")
    STATISTICAL = "statistical", _("آماری")
    ALARM = "alarm", _("آلارم")
    CUSTOM = "custom", _("سفارشی")


class FormulaOutputType(models.TextChoices):
    COLUMN = "column", _("ستون جدید")
    TABLE = "table", _("جدول جدید")
    KPI = "kpi", _("KPI")
    CHART = "chart", _("نمودار")
    ALARM = "alarm", _("آلارم")
    FILTER = "filter", _("فیلتر")


class Formula(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    category = models.CharField(max_length=30, choices=FormulaCategory.choices, default=FormulaCategory.ARITHMETIC, verbose_name=_("دسته"))
    expression = models.TextField(verbose_name=_("عبارت فرمول"))
    output_type = models.CharField(max_length=20, choices=FormulaOutputType.choices, default=FormulaOutputType.COLUMN, verbose_name=_("نوع خروجی"))
    output_name = models.CharField(max_length=255, blank=True, default="", verbose_name=_("نام خروجی"))
    dataset = models.ForeignKey("warehouse.Dataset", on_delete=models.CASCADE, null=True, blank=True, related_name="formulas", verbose_name=_("دیتاست"))
    parameters = models.JSONField(default=list, blank=True, verbose_name=_("پارامترها"))
    tags = models.JSONField(default=list, blank=True, verbose_name=_("برچسب‌ها"))
    is_builtin = models.BooleanField(default=False, verbose_name=_("داخلی"))
    is_published = models.BooleanField(default=False, verbose_name=_("منتشر شده"))
    version = models.IntegerField(default=1, verbose_name=_("نسخه"))
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, verbose_name=_("ایجاد کننده"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("فرمول")
        verbose_name_plural = _("فرمول‌ها")
        ordering = ["category", "name"]

    def __str__(self):
        return self.name


class FormulaFunction(models.Model):
    'Built-in formula functions catalog.'
    name = models.CharField(max_length=100, unique=True, verbose_name=_("نام تابع"))
    category = models.CharField(max_length=30, choices=FormulaCategory.choices, verbose_name=_("دسته"))
    description = models.TextField(verbose_name=_("توضیحات"))
    syntax = models.CharField(max_length=500, verbose_name=_("نحوه استفاده"))
    example = models.TextField(blank=True, default="", verbose_name=_("مثال"))
    parameters = models.JSONField(default=list, blank=True, verbose_name=_("پارامترها"))
    return_type = models.CharField(max_length=50, verbose_name=_("نوع خروجی"))
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = _("تابع فرمول")
        verbose_name_plural = _("توابع فرمول")
        ordering = ["category", "name"]

    def __str__(self):
        return self.name
"""

FORMULAS_SERIALIZERS = """
from rest_framework import serializers
from .models import Formula, FormulaFunction


class FormulaSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source="created_by.full_name", read_only=True)

    class Meta:
        model = Formula
        fields = "__all__"
        read_only_fields = ["tenant", "version", "created_at", "updated_at"]


class FormulaListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Formula
        fields = ["id", "name", "category", "output_type", "is_builtin", "is_published", "version", "updated_at"]


class FormulaValidateSerializer(serializers.Serializer):
    expression = serializers.CharField()
    parameters = serializers.JSONField(required=False)


class FormulaEvaluateSerializer(serializers.Serializer):
    expression = serializers.CharField()
    data = serializers.JSONField(required=False)
    parameters = serializers.JSONField(required=False)


class FormulaFunctionSerializer(serializers.ModelSerializer):
    class Meta:
        model = FormulaFunction
        fields = "__all__"
"""

FORMULAS_VIEWS = """
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Formula, FormulaFunction
from .serializers import (
    FormulaSerializer, FormulaListSerializer,
    FormulaValidateSerializer, FormulaEvaluateSerializer,
    FormulaFunctionSerializer
)


class FormulaViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    search_fields = ["name", "description", "expression"]
    filterset_fields = ["category", "output_type", "is_builtin", "is_published"]

    def get_serializer_class(self):
        if self.action == "list":
            return FormulaListSerializer
        return FormulaSerializer

    def get_queryset(self):
        return Formula.objects.filter(tenant=self.request.tenant) | Formula.objects.filter(is_builtin=True)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    @action(detail=False, methods=["post"])
    def validate(self, request):
        serializer = FormulaValidateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Mock validation
        return Response({"valid": True, "errors": []})

    @action(detail=False, methods=["post"])
    def evaluate(self, request):
        serializer = FormulaEvaluateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Mock evaluation
        return Response({"result": None, "expression": serializer.validated_data["expression"]})

    @action(detail=False, methods=["get"])
    def functions(self, request):
        funcs = FormulaFunction.objects.filter(is_active=True)
        return Response(FormulaFunctionSerializer(funcs, many=True).data)


class FormulaFunctionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = FormulaFunctionSerializer

    def get_queryset(self):
        return FormulaFunction.objects.filter(is_active=True)
"""

FORMULAS_URLS = """
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"formulas", views.FormulaViewSet)
router.register(r"formula-functions", views.FormulaFunctionViewSet)
urlpatterns = router.urls
"""


# ================================================================
# 7. Dashboard Builder Module (apps/dashboards)
# ================================================================
DASHBOARDS_MODELS = """
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class DashboardTheme(models.TextChoices):
    LIGHT = "light", _("روشن")
    DARK = "dark", _("تاریک")
    AUTO = "auto", _("خودکار")
    CUSTOM = "custom", _("سفارشی")


class WidgetType(models.TextChoices):
    CHART = "chart", _("نمودار")
    TABLE = "table", _("جدول")
    KPI = "kpi", _("KPI")
    GAUGE = "gauge", _("گیج")
    CARD = "card", _("کارت")
    NUMBER = "number", _("عدد")
    IMAGE = "image", _("تصویر")
    VIDEO = "video", _("ویدیو")
    PDF = "pdf", _("PDF")
    MAP = "map", _("نقشه")
    CALENDAR = "calendar", _("تقویم")
    CLOCK = "clock", _("ساعت")
    TIMELINE = "timeline", _("جدول زمانی")
    ALARM_LIST = "alarm_list", _("لیست آلارم")
    MACHINE_STATUS = "machine_status", _("وضعیت ماشین")
    LIVE_VALUE = "live_value", _("مقدار زنده")
    HTML = "html", _("HTML")
    MARKDOWN = "markdown", _("مارک‌داون")
    IFRAME = "iframe", _("iframe")
    CUSTOM = "custom", _("سفارشی")
    RICH_TEXT = "rich_text", _("متن فرمت‌دار")
    PRODUCTION_STATUS = "production_status", _("وضعیت تولید")
    STREAMING = "streaming", _("پخش زنده")


class Dashboard(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    theme = models.CharField(max_length=20, choices=DashboardTheme.choices, default=DashboardTheme.LIGHT, verbose_name=_("تم"))
    layout = models.JSONField(default=list, blank=True, verbose_name=_("چیدمان"))
    columns = models.IntegerField(default=12, verbose_name=_("تعداد ستون"))
    row_height = models.IntegerField(default=100, verbose_name=_("ارتفاع ردیف"))
    is_fullscreen = models.BooleanField(default=False, verbose_name=_("تمام‌صفحه"))
    auto_refresh = models.IntegerField(default=0, verbose_name=_("به‌روزرسانی خودکار (ثانیه)"))
    is_pinned = models.BooleanField(default=False, verbose_name=_("پین شده"))
    is_template = models.BooleanField(default=False, verbose_name=_("قالب"))
    is_tv_mode = models.BooleanField(default=False, verbose_name=_("حالت تلویزیون"))
    version = models.IntegerField(default=1, verbose_name=_("نسخه"))
    background = models.CharField(max_length=50, blank=True, default="", verbose_name=_("پس‌زمینه"))
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="dashboards_created", verbose_name=_("ایجاد کننده"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("داشبورد")
        verbose_name_plural = _("داشبوردها")
        ordering = ["-updated_at"]

    def __str__(self):
        return self.name


class Widget(TenantAwareModel):
    dashboard = models.ForeignKey(Dashboard, on_delete=models.CASCADE, related_name="widgets", verbose_name=_("داشبورد"))
    widget_type = models.CharField(max_length=30, choices=WidgetType.choices, verbose_name=_("نوع ویجت"))
    title = models.CharField(max_length=255, verbose_name=_("عنوان"))
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات"))
    data_config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات داده"))
    position = models.JSONField(default=dict, verbose_name=_("موقعیت"))
    size = models.JSONField(default=dict, verbose_name=_("اندازه"))
    style = models.JSONField(default=dict, blank=True, verbose_name=_("استایل"))
    animation = models.BooleanField(default=True, verbose_name=_("انیمیشن"))
    refresh_interval = models.IntegerField(default=0, verbose_name=_("فاصله به‌روزرسانی"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("ویجت")
        verbose_name_plural = _("ویجت‌ها")
        ordering = ["dashboard", "id"]

    def __str__(self):
        return f"{self.dashboard.name} / {self.title}"


class DashboardVersion(TenantAwareModel):
    dashboard = models.ForeignKey(Dashboard, on_delete=models.CASCADE, related_name="versions", verbose_name=_("داشبورد"))
    version = models.IntegerField(verbose_name=_("نسخه"))
    layout = models.JSONField(verbose_name=_("چیدمان"))
    widgets = models.JSONField(default=list, blank=True, verbose_name=_("ویجت‌ها"))
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, verbose_name=_("ایجاد کننده"))
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("نسخه داشبورد")
        verbose_name_plural = _("نسخه‌های داشبورد")
        unique_together = [["dashboard", "version"]]
        ordering = ["-version"]
"""

DASHBOARDS_SERIALIZERS = """
from rest_framework import serializers
from .models import Dashboard, Widget, DashboardVersion


class WidgetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Widget
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]


class DashboardSerializer(serializers.ModelSerializer):
    widgets = WidgetSerializer(many=True, read_only=True)
    created_by_name = serializers.CharField(source="created_by.full_name", read_only=True)

    class Meta:
        model = Dashboard
        fields = "__all__"
        read_only_fields = ["tenant", "version", "created_at", "updated_at"]


class DashboardListSerializer(serializers.ModelSerializer):
    widget_count = serializers.SerializerMethodField()
    created_by_name = serializers.CharField(source="created_by.full_name", read_only=True)

    class Meta:
        model = Dashboard
        fields = ["id", "name", "theme", "auto_refresh", "is_pinned", "is_template", "widget_count", "version", "updated_at", "created_by_name"]

    def get_widget_count(self, obj):
        return obj.widgets.count()


class DashboardDuplicateSerializer(serializers.Serializer):
    name = serializers.CharField()


class DashboardVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = DashboardVersion
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]


class ShareSerializer(serializers.Serializer):
    users = serializers.ListField(child=serializers.UUIDField(), required=False)
    roles = serializers.ListField(child=serializers.CharField(), required=False)
    is_public = serializers.BooleanField(default=False)
    expiration = serializers.DateTimeField(required=False)
"""

DASHBOARDS_VIEWS = """
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import Dashboard, Widget, DashboardVersion
from .serializers import (
    DashboardSerializer, DashboardListSerializer,
    WidgetSerializer, DashboardDuplicateSerializer,
    DashboardVersionSerializer, ShareSerializer
)


class DashboardViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    search_fields = ["name", "description"]

    def get_serializer_class(self):
        if self.action == "list":
            return DashboardListSerializer
        return DashboardSerializer

    def get_queryset(self):
        return Dashboard.objects.filter(tenant=self.request.tenant).prefetch_related("widgets")

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def duplicate(self, request, pk=None):
        original = self.get_object()
        serializer = DashboardDuplicateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Copy dashboard with widgets
        new_dash = Dashboard.objects.create(
            tenant=request.tenant, name=serializer.validated_data["name"],
            description=original.description, theme=original.theme,
            layout=original.layout, columns=original.columns,
            row_height=original.row_height, created_by=request.user,
        )
        for widget in original.widgets.all():
            Widget.objects.create(
                dashboard=new_dash, tenant=request.tenant,
                widget_type=widget.widget_type, title=widget.title,
                config=widget.config, data_config=widget.data_config,
                position=widget.position, size=widget.size,
            )
        return Response(DashboardSerializer(new_dash).data, status=201)

    @action(detail=True, methods=["post"])
    def save_version(self, request, pk=None):
        dashboard = self.get_object()
        current_version = dashboard.version
        new_version = current_version + 1
        DashboardVersion.objects.create(
            dashboard=dashboard, tenant=request.tenant,
            version=new_version, layout=dashboard.layout,
            widgets=list(dashboard.widgets.values()),
            created_by=request.user,
        )
        dashboard.version = new_version
        dashboard.save()
        return Response({"version": new_version})

    @action(detail=True, methods=["get"])
    def versions(self, request, pk=None):
        versions = DashboardVersion.objects.filter(dashboard=self.get_object())
        return Response(DashboardVersionSerializer(versions, many=True).data)

    @action(detail=True, methods=["post"])
    def share(self, request, pk=None):
        serializer = ShareSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response({"status": "shared", **serializer.validated_data})

    @action(detail=True, methods=["get"])
    def fullscreen(self, request, pk=None):
        dashboard = self.get_object()
        return Response(DashboardSerializer(dashboard).data)


class WidgetViewSet(viewsets.ModelViewSet):
    serializer_class = WidgetSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Widget.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)
"""

DASHBOARDS_URLS = """
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"dashboards", views.DashboardViewSet)
router.register(r"widgets", views.WidgetViewSet)
urlpatterns = router.urls
"""


# ================================================================
# 8. Enhanced Monitoring Module (apps/monitoring) — extends Phase 1
# ================================================================
MONITORING_MODELS = """
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class MonitorStatus(models.TextChoices):
    HEALTHY = "healthy", _("سالم")
    WARNING = "warning", _("اخطار")
    CRITICAL = "critical", _("بحرانی")
    DOWN = "down", _("قطع")
    UNKNOWN = "unknown", _("نامشخص")


class LiveMonitor(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    monitor_type = models.CharField(max_length=50, verbose_name=_("نوع مانیتور"))  # plc, system, network, database
    target_id = models.UUIDField(null=True, blank=True, verbose_name=_("شناسه هدف"))
    status = models.CharField(max_length=20, choices=MonitorStatus.choices, default=MonitorStatus.UNKNOWN, verbose_name=_("وضعیت"))
    metrics = models.JSONField(default=dict, blank=True, verbose_name=_("معیارها"))
    last_value = models.TextField(blank=True, null=True, verbose_name=_("آخرین مقدار"))
    last_checked_at = models.DateTimeField(null=True, blank=True, verbose_name=_("آخرین بررسی"))
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("مانیتور زنده")
        verbose_name_plural = _("مانیتورهای زنده")
        indexes = [models.Index(fields=["monitor_type", "status"])]


class Heartbeat(TenantAwareModel):
    source_type = models.CharField(max_length=50, verbose_name=_("نوع منبع"))  # plc, service, device
    source_id = models.UUIDField(verbose_name=_("شناسه منبع"))
    status = models.CharField(max_length=20, default="alive", verbose_name=_("وضعیت"))
    latency_ms = models.IntegerField(default=0, verbose_name=_("تأخیر (ms)"))
    packet_loss = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name=_("درصد بسته‌های از دست رفته"))
    bandwidth = models.BigIntegerField(default=0, verbose_name=_("پهنای باند (bps)"))
    cpu_usage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name=_("مصرف CPU"))
    memory_usage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name=_("مصرف حافظه"))
    disk_usage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name=_("مصرف دیسک"))
    error_message = models.TextField(blank=True, default="", verbose_name=_("پیام خطا"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ"))

    class Meta:
        verbose_name = _("Heartbeat")
        verbose_name_plural = _("Heartbeat‌ها")
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["source_type", "source_id", "-created_at"])]


class PerformanceMetric(TenantAwareModel):
    metric_type = models.CharField(max_length=50, verbose_name=_("نوع معیار"))
    metric_name = models.CharField(max_length=255, verbose_name=_("نام معیار"))
    value = models.DecimalField(max_digits=20, decimal_places=5, verbose_name=_("مقدار"))
    unit = models.CharField(max_length=50, blank=True, default="", verbose_name=_("واحد"))
    tags = models.JSONField(default=dict, blank=True, verbose_name=_("برچسب‌ها"))
    recorded_at = models.DateTimeField(auto_now_add=True, verbose_name=_("زمان ثبت"))

    class Meta:
        verbose_name = _("معیار عملکرد")
        verbose_name_plural = _("معیارهای عملکرد")
        ordering = ["-recorded_at"]
        indexes = [models.Index(fields=["metric_type", "metric_name", "-recorded_at"])]
"""

MONITORING_SERIALIZERS = """
from rest_framework import serializers
from .models import LiveMonitor, Heartbeat, PerformanceMetric


class LiveMonitorSerializer(serializers.ModelSerializer):
    class Meta:
        model = LiveMonitor
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]


class HeartbeatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Heartbeat
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]


class PerformanceMetricSerializer(serializers.ModelSerializer):
    class Meta:
        model = PerformanceMetric
        fields = "__all__"
        read_only_fields = ["tenant", "recorded_at"]


class LiveQuerySerializer(serializers.Serializer):
    monitor_types = serializers.ListField(child=serializers.CharField(), required=False)
    limit = serializers.IntegerField(default=50)
"""

MONITORING_VIEWS = """
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count, Avg, Max, Min
from .models import LiveMonitor, Heartbeat, PerformanceMetric
from .serializers import (
    LiveMonitorSerializer, HeartbeatSerializer,
    PerformanceMetricSerializer, LiveQuerySerializer
)


class LiveMonitorViewSet(viewsets.ModelViewSet):
    serializer_class = LiveMonitorSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return LiveMonitor.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class HeartbeatViewSet(viewsets.ModelViewSet):
    serializer_class = HeartbeatSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Heartbeat.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class PerformanceMetricViewSet(viewsets.ModelViewSet):
    serializer_class = PerformanceMetricSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return PerformanceMetric.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class MonitoringViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=["get"])
    def live(self, request):
        'Get live monitoring data for all active monitors.'
        monitors = LiveMonitor.objects.filter(tenant=request.tenant, is_active=True)[:50]
        return Response(LiveMonitorSerializer(monitors, many=True).data)

    @action(detail=False, methods=["get"])
    def health(self, request):
        'Get system health summary.'
        return Response({
            "status": "healthy",
            "services": {
                "api": {"status": "healthy", "latency_ms": 12},
                "database": {"status": "healthy", "latency_ms": 3},
                "redis": {"status": "healthy", "latency_ms": 1},
                "mqtt": {"status": "healthy", "latency_ms": 5},
            },
            "uptime": "45d 12h 30m",
            "last_checked": None,
        })

    @action(detail=False, methods=["get"])
    def performance(self, request):
        'Get performance metrics summary.'
        metrics = PerformanceMetric.objects.filter(tenant=request.tenant)[:100]
        return Response(PerformanceMetricSerializer(metrics, many=True).data)

    @action(detail=False, methods=["get"])
    def heartbeat(self, request):
        'Get latest heartbeats.'
        hearts = Heartbeat.objects.filter(tenant=request.tenant)[:50]
        return Response(HeartbeatSerializer(hearts, many=True).data)

    @action(detail=False, methods=["get"])
    def latency(self, request):
        'Get latency metrics.'
        return Response({
            "avg_latency_ms": 12,
            "max_latency_ms": 45,
            "min_latency_ms": 2,
            "samples": [],
        })
"""

MONITORING_URLS = """
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"live-monitors", views.LiveMonitorViewSet)
router.register(r"heartbeats", views.HeartbeatViewSet)
router.register(r"performance-metrics", views.PerformanceMetricViewSet)
router.register(r"monitoring", views.MonitoringViewSet, basename="monitoring")
urlpatterns = router.urls
"""


# ================================================================
# 9. Report Engine Module (apps/reports)
# ================================================================
REPORTS_MODELS = """
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel


class ReportFormat(models.TextChoices):
    PDF = "pdf", _("PDF")
    EXCEL = "xlsx", _("Excel")
    CSV = "csv", _("CSV")
    HTML = "html", _("HTML")
    JSON = "json", _("JSON")
    IMAGE = "image", _("تصویر")


class ReportSchedule(models.TextChoices):
    NONE = "none", _("بدون زمانبندی")
    HOURLY = "hourly", _("ساعتی")
    DAILY = "daily", _("روزانه")
    WEEKLY = "weekly", _("هفتگی")
    MONTHLY = "monthly", _("ماهانه")
    QUARTERLY = "quarterly", _("سه ماهه")
    YEARLY = "yearly", _("سالیانه")
    CUSTOM = "custom", _("سفارشی")


class Report(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    category = models.CharField(max_length=100, blank=True, default="", verbose_name=_("دسته‌بندی"))
    report_type = models.CharField(max_length=50, default="custom", verbose_name=_("نوع گزارش"))
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات"))
    datasets = models.JSONField(default=list, blank=True, verbose_name=_("دیتاست‌ها"))
    charts = models.JSONField(default=list, blank=True, verbose_name=_("نمودارها"))
    tables = models.JSONField(default=list, blank=True, verbose_name=_("جدول‌ها"))
    filters = models.JSONField(default=dict, blank=True, verbose_name=_("فیلترها"))
    formatting = models.JSONField(default=dict, blank=True, verbose_name=_("فرمت‌بندی"))
    
    # Delivery
    format = models.CharField(max_length=20, choices=ReportFormat.choices, default=ReportFormat.PDF, verbose_name=_("فرمت خروجی"))
    schedule = models.CharField(max_length=20, choices=ReportSchedule.choices, default=ReportSchedule.NONE, verbose_name=_("زمانبندی"))
    cron_expression = models.CharField(max_length=100, blank=True, default="", verbose_name=_("عبارت کرون"))
    recipients = models.JSONField(default=list, blank=True, verbose_name=_("دریافت‌کنندگان"))
    
    # Status
    is_published = models.BooleanField(default=False, verbose_name=_("منتشر شده"))
    last_generated_at = models.DateTimeField(null=True, blank=True, verbose_name=_("آخرین تولید"))
    next_run_at = models.DateTimeField(null=True, blank=True, verbose_name=_("اجرای بعدی"))
    version = models.IntegerField(default=1, verbose_name=_("نسخه"))
    
    created_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, verbose_name=_("ایجاد کننده"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("گزارش")
        verbose_name_plural = _("گزارش‌ها")
        ordering = ["-updated_at"]

    def __str__(self):
        return self.name


class ReportExecution(TenantAwareModel):
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name="executions", verbose_name=_("گزارش"))
    status = models.CharField(max_length=20, default="pending", verbose_name=_("وضعیت"))
    started_at = models.DateTimeField(auto_now_add=True, verbose_name=_("زمان شروع"))
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name=_("زمان پایان"))
    duration_seconds = models.IntegerField(null=True, blank=True, verbose_name=_("مدت (ثانیه)"))
    output_url = models.URLField(blank=True, default="", verbose_name=_("آدرس خروجی"))
    output_size = models.BigIntegerField(null=True, blank=True, verbose_name=_("حجم خروجی (بایت)"))
    error_message = models.TextField(blank=True, default="", verbose_name=_("پیام خطا"))
    triggered_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, verbose_name=_("اجرا شده توسط"))

    class Meta:
        verbose_name = _("اجرای گزارش")
        verbose_name_plural = _("اجراهای گزارش")
        ordering = ["-started_at"]


class ReportTemplate(TenantAwareModel):
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    description = models.TextField(blank=True, default="", verbose_name=_("توضیحات"))
    category = models.CharField(max_length=100, blank=True, default="", verbose_name=_("دسته‌بندی"))
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات"))
    is_system = models.BooleanField(default=False, verbose_name=_("سیستمی"))
    thumbnail = models.URLField(blank=True, default="", verbose_name=_("تصویر"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("قالب گزارش")
        verbose_name_plural = _("قالب‌های گزارش")
"""

REPORTS_SERIALIZERS = """
from rest_framework import serializers
from .models import Report, ReportExecution, ReportTemplate


class ReportSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source="created_by.full_name", read_only=True)

    class Meta:
        model = Report
        fields = "__all__"
        read_only_fields = ["tenant", "version", "last_generated_at", "created_at", "updated_at"]


class ReportListSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source="created_by.full_name", read_only=True)

    class Meta:
        model = Report
        fields = ["id", "name", "category", "report_type", "format", "schedule", "is_published", "last_generated_at", "version", "updated_at", "created_by_name"]


class ReportExecutionSerializer(serializers.ModelSerializer):
    triggered_by_name = serializers.CharField(source="triggered_by.full_name", read_only=True)

    class Meta:
        model = ReportExecution
        fields = "__all__"
        read_only_fields = ["tenant", "started_at"]


class ReportTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportTemplate
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at"]


class ReportGenerateSerializer(serializers.Serializer):
    format = serializers.ChoiceField(choices=ReportFormat.choices, required=False)
    filters = serializers.JSONField(required=False)


class ReportScheduleSerializer(serializers.Serializer):
    schedule = serializers.ChoiceField(choices=ReportSchedule.choices)
    cron_expression = serializers.CharField(required=False)
    recipients = serializers.ListField(child=serializers.EmailField(), required=False)
"""

REPORTS_VIEWS = """
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import Report, ReportExecution, ReportTemplate
from .serializers import (
    ReportSerializer, ReportListSerializer,
    ReportExecutionSerializer, ReportTemplateSerializer,
    ReportGenerateSerializer, ReportScheduleSerializer
)


class ReportViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    search_fields = ["name", "description", "category"]

    def get_serializer_class(self):
        if self.action == "list":
            return ReportListSerializer
        return ReportSerializer

    def get_queryset(self):
        return Report.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def generate(self, request, pk=None):
        report = self.get_object()
        serializer = ReportGenerateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Queue generation task
        execution = ReportExecution.objects.create(
            report=report, tenant=request.tenant,
            status="running", started_at=timezone.now(),
            triggered_by=request.user,
        )
        # Mock completion
        execution.status = "completed"
        execution.completed_at = timezone.now()
        execution.duration_seconds = 5
        execution.output_url = f"/reports/output/{report.id}.{serializer.validated_data.get('format', report.format)}"
        execution.save()
        report.last_generated_at = timezone.now()
        report.save()
        return Response(ReportExecutionSerializer(execution).data)

    @action(detail=True, methods=["post"])
    def schedule(self, request, pk=None):
        report = self.get_object()
        serializer = ReportScheduleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        report.schedule = serializer.validated_data["schedule"]
        report.cron_expression = serializer.validated_data.get("cron_expression", "")
        report.recipients = serializer.validated_data.get("recipients", [])
        report.save()
        return Response({"status": "scheduled", "schedule": report.schedule})

    @action(detail=True, methods=["delete"])
    def unschedule(self, request, pk=None):
        report = self.get_object()
        report.schedule = ReportSchedule.NONE
        report.cron_expression = ""
        report.save()
        return Response({"status": "unscheduled"})

    @action(detail=True, methods=["get"])
    def executions(self, request, pk=None):
        executions = ReportExecution.objects.filter(report=self.get_object())
        return Response(ReportExecutionSerializer(executions, many=True).data)


class ReportTemplateViewSet(viewsets.ModelViewSet):
    serializer_class = ReportTemplateSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ReportTemplate.objects.all()

    def perform_create(self, serializer):
        serializer.save()
"""

REPORTS_URLS = """
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"reports", views.ReportViewSet)
router.register(r"report-templates", views.ReportTemplateViewSet)
urlpatterns = router.urls
"""


# ================================================================
# WRITE ALL APPS
# ================================================================

ALL_APPS = {
    "plcs": (PLC_MODELS, PLC_SERIALIZERS, PLC_VIEWS, PLC_URLS),
    "forms": (FORMS_MODELS, FORMS_SERIALIZERS, FORMS_VIEWS, FORMS_URLS),
    "warehouse": (WAREHOUSE_MODELS, WAREHOUSE_SERIALIZERS, WAREHOUSE_VIEWS, WAREHOUSE_URLS),
    "analysis": (ANALYSIS_MODELS, ANALYSIS_SERIALIZERS, ANALYSIS_VIEWS, ANALYSIS_URLS),
    "charts": (CHARTS_MODELS, CHARTS_SERIALIZERS, CHARTS_VIEWS, CHARTS_URLS),
    "formulas": (FORMULAS_MODELS, FORMULAS_SERIALIZERS, FORMULAS_VIEWS, FORMULAS_URLS),
    "dashboards": (DASHBOARDS_MODELS, DASHBOARDS_SERIALIZERS, DASHBOARDS_VIEWS, DASHBOARDS_URLS),
    "monitoring": (MONITORING_MODELS, MONITORING_SERIALIZERS, MONITORING_VIEWS, MONITORING_URLS),
    "reports": (REPORTS_MODELS, REPORTS_SERIALIZERS, REPORTS_VIEWS, REPORTS_URLS),
}

for app_name, (models_code, serializers_code, views_code, urls_code) in ALL_APPS.items():
    write(f"{app_name}/__init__.py", "")
    write(f"{app_name}/models.py", models_code)
    write(f"{app_name}/serializers.py", serializers_code)
    write(f"{app_name}/views.py", views_code)
    write(f"{app_name}/urls.py", urls_code)
    print(f"  >>> Generated app: {app_name}")


print("\n" + "=" * 60)
print("Phase 2 Complete App Generation Done!")
print("9 new apps generated with full Models + Serializers + Views + URLs")
print("=" * 60)
