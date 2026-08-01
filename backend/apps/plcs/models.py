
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
