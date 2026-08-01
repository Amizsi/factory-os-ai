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
