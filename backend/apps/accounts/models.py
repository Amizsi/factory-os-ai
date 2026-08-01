"""
User Model — Custom user with multi-tenant support.

Features:
- Email-based authentication (no username)
- Multi-tenant via TenantUser through model
- MFA (TOTP, Email OTP, SMS OTP)
- Device tracking
- Session management
- Digital signature support
"""

import uuid
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.core.mail import send_mail
from .managers import UserManager


class User(AbstractBaseUser, PermissionsMixin):
    """Custom user model with email as username field."""

    # Basic Info
    email = models.EmailField(
        unique=True,
        max_length=255,
        verbose_name=_("ایمیل"),
        db_index=True,
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        default='',
        verbose_name=_("تلفن همراه"),
    )
    full_name = models.CharField(
        max_length=255,
        verbose_name=_("نام و نام خانوادگی"),
    )
    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
        verbose_name=_("تصویر پروفایل"),
    )

    # Auth Status
    is_active = models.BooleanField(default=True, verbose_name=_("فعال"))
    is_staff = models.BooleanField(default=False, verbose_name=_("کارمند"))
    is_superuser = models.BooleanField(default=False, verbose_name=_("مدیر کل"))

    # MFA
    mfa_enabled = models.BooleanField(default=False, verbose_name=_("احراز هویت دو مرحله‌ای"))
    mfa_secret = models.CharField(max_length=64, blank=True, default='', verbose_name=_("کلید TOTP"))
    mfa_method = models.CharField(
        max_length=20,
        choices=[
            ('totp', _('برنامه احراز هویت')),
            ('email', _('ایمیل OTP')),
            ('sms', _('پیامک OTP')),
        ],
        default='totp',
        verbose_name=_("روش احراز هویت دو مرحله‌ای"),
    )

    # Password state
    password_changed_at = models.DateTimeField(
        default=timezone.now,
        verbose_name=_("تاریخ آخرین تغییر رمز"),
    )
    password_expire_at = models.DateTimeField(
        blank=True, null=True,
        verbose_name=_("تاریخ انقضای رمز"),
    )

    # Account state
    is_locked = models.BooleanField(default=False, verbose_name=_("قفل شده"))
    locked_at = models.DateTimeField(blank=True, null=True)
    login_attempts = models.PositiveIntegerField(default=0, verbose_name=_("تعداد تلاش‌های ناموفق"))
    last_login_ip = models.GenericIPAddressField(blank=True, null=True)
    last_login_device = models.CharField(max_length=500, blank=True, default='')

    # Timestamps
    date_joined = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True, editable=False)

    # Timezone / Locale
    timezone = models.CharField(max_length=64, default='Asia/Tehran', verbose_name=_("منطقه زمانی"))
    language = models.CharField(max_length=10, default='fa', verbose_name=_("زبان"))

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['full_name']

    class Meta:
        verbose_name = _("کاربر")
        verbose_name_plural = _("کاربران")
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['is_active']),
            models.Index(fields=['is_locked']),
        ]

    def __str__(self):
        return f"{self.full_name} ({self.email})"

    def clean(self):
        super().clean()
        self.email = self.__class__.objects.normalize_email(self.email)

    def get_full_name(self):
        return self.full_name

    def get_short_name(self):
        return self.full_name.split()[0] if self.full_name else self.email

    def email_user(self, subject, message, from_email=None, **kwargs):
        send_mail(subject, message, from_email, [self.email], **kwargs)

    @property
    def is_super_admin(self):
        return self.is_superuser

    @property
    def has_mfa(self):
        return self.mfa_enabled

    def increment_login_attempts(self):
        self.login_attempts += 1
        if self.login_attempts >= 5:
            self.is_locked = True
            self.locked_at = timezone.now()
        self.save(update_fields=['login_attempts', 'is_locked', 'locked_at'])

    def reset_login_attempts(self):
        self.login_attempts = 0
        self.is_locked = False
        self.locked_at = None
        self.save(update_fields=['login_attempts', 'is_locked', 'locked_at'])

    def soft_delete(self):
        self.deleted_at = timezone.now()
        self.is_active = False
        self.save(update_fields=['deleted_at', 'is_active'])

    def restore(self):
        self.deleted_at = None
        self.is_active = True
        self.save(update_fields=['deleted_at', 'is_active'])


class TenantUser(models.Model):
    """User membership in a tenant with a specific role."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        'tenants.Tenant',
        on_delete=models.CASCADE,
        related_name='tenant_users',
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='tenant_users',
    )
    role = models.ForeignKey(
        'roles.Role',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='tenant_users',
    )
    is_active = models.BooleanField(default=True)
    joined_at = models.DateTimeField(auto_now_add=True)
    invited_at = models.DateTimeField(blank=True, null=True)
    invited_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='invited_users',
    )

    class Meta:
        unique_together = ['tenant', 'user']
        verbose_name = _("عضویت در کارخانه")
        verbose_name_plural = _("اعضای کارخانه")
        indexes = [
            models.Index(fields=['tenant', 'user']),
        ]

    def __str__(self):
        return f"{self.user.email} @ {self.tenant.name}"


class UserSession(models.Model):
    """Active user sessions with device info."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sessions',
    )
    tenant = models.ForeignKey(
        'tenants.Tenant',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    token_jti = models.CharField(max_length=255, unique=True, db_index=True)
    device_name = models.CharField(max_length=255, blank=True, default='')
    device_type = models.CharField(max_length=50, blank=True, default='')
    device_fingerprint = models.CharField(max_length=255, blank=True, default='')
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True, default='')
    location = models.CharField(max_length=255, blank=True, default='')
    is_trusted = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    last_activity = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    class Meta:
        verbose_name = _("نشست کاربر")
        verbose_name_plural = _("نشست‌های کاربر")
        indexes = [
            models.Index(fields=['user', 'is_active']),
            models.Index(fields=['token_jti']),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.device_name}"


class MFAMethod(models.Model):
    """Multi-factor authentication methods per user."""

    class MethodType(models.TextChoices):
        TOTP = 'totp', _('برنامه احراز هویت')
        EMAIL = 'email', _('ایمیل OTP')
        SMS = 'sms', _('پیامک OTP')
        RECOVERY = 'recovery', _('کد بازیابی')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='mfa_methods',
    )
    method_type = models.CharField(
        max_length=20,
        choices=MethodType.choices,
    )
    secret = models.CharField(max_length=255, blank=True, default='')
    is_primary = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    last_used_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        verbose_name = _("روش احراز هویت دو مرحله‌ای")
        verbose_name_plural = _("روش‌های احراز هویت دو مرحله‌ای")


class RecoveryCode(models.Model):
    """One-time recovery codes for MFA backup."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='recovery_codes',
    )
    code = models.CharField(max_length=64, db_index=True)
    is_used = models.BooleanField(default=False)
    used_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("کد بازیابی")
        verbose_name_plural = _("کدهای بازیابی")


class LoginHistory(models.Model):
    """Record of all login attempts."""

    class LoginResult(models.TextChoices):
        SUCCESS = 'success', _('موفق')
        FAILED = 'failed', _('ناموفق')
        LOCKED = 'locked', _('حساب قفل')
        MFA_FAILED = 'mfa_failed', _('خطا در احراز هویت دو مرحله‌ای')
        EXPIRED = 'expired', _('نشست منقضی')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='login_history',
        null=True,
        blank=True,
    )
    tenant = models.ForeignKey(
        'tenants.Tenant',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    email_attempted = models.EmailField(max_length=255, blank=True, default='')
    result = models.CharField(max_length=20, choices=LoginResult.choices)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True, default='')
    device_fingerprint = models.CharField(max_length=255, blank=True, default='')
    location = models.CharField(max_length=255, blank=True, default='')
    fail_reason = models.CharField(max_length=255, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        verbose_name = _("تاریخچه ورود")
        verbose_name_plural = _("تاریخچه ورودها")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['result']),
            models.Index(fields=['ip_address']),
        ]


class TrustedDevice(models.Model):
    """Devices trusted by user for MFA bypass."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='trusted_devices',
    )
    device_fingerprint = models.CharField(max_length=255, db_index=True)
    device_name = models.CharField(max_length=255, blank=True, default='')
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    trusted_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    class Meta:
        verbose_name = _("دستگاه مورد اعتماد")
        verbose_name_plural = _("دستگاه‌های مورد اعتماد")


class PasswordHistory(models.Model):
    """Historical passwords to prevent reuse."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='password_history',
    )
    password_hash = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("تاریخچه رمز عبور")
        verbose_name_plural = _("تاریخچه رمزهای عبور")
        ordering = ['-created_at']
