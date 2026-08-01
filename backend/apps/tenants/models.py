"""
Tenant (Factory) Model — Core multi-tenant entity.

Every factory is a Tenant with its own:
- Subdomain / custom domain
- Theme (logo, colors, language)
- License and plan
- Feature flags
- Settings
"""

from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel, TimeStampedModel


class Tenant(TimeStampedModel):
    """A factory/organization tenant in the system."""

    class Status(models.TextChoices):
        PENDING = 'pending', _('در انتظار')
        ACTIVE = 'active', _('فعال')
        SUSPENDED = 'suspended', _('تعلیق شده')
        ARCHIVED = 'archived', _('بایگانی شده')
        DELETED = 'deleted', _('حذف شده')

    class IndustryType(models.TextChoices):
        STEEL = 'steel', _('فولاد و متالورژی')
        CEMENT = 'cement', _('سیمان')
        PETROchemical = 'petrochemical', _('پتروشیمی')
        FOOD = 'food', _('صنایع غذایی')
        AUTO = 'automotive', _('خودروسازی')
        TEXTILE = 'textile', _('نساجی')
        CHEMICAL = 'chemical', _('شیمیایی')
        PHARMA = 'pharmaceutical', _('داروسازی')
        MINING = 'mining', _('معدن')
        ELECTRONICS = 'electronics', _('الکترونیک')
        OTHER = 'other', _('سایر')

    # Basic Info
    name = models.CharField(max_length=255, verbose_name=_("نام کارخانه"))
    code = models.CharField(
        max_length=50,
        unique=True,
        verbose_name=_("کد کارخانه"),
        help_text=_("کد یکتای کارخانه (مثال: FA-001)"),
    )
    slug = models.SlugField(
        max_length=100,
        unique=True,
        verbose_name=_("شناسه"),
        help_text=_("شناسه یکتا برای زیردامنه"),
    )
    industry_type = models.CharField(
        max_length=50,
        choices=IndustryType.choices,
        default=IndustryType.OTHER,
        verbose_name=_("نوع صنعت"),
    )

    # Domain & Branding
    domain = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name=_("دامنه اختصاصی"),
        help_text=_("example.com"),
    )
    logo = models.ImageField(
        upload_to='tenants/logos/',
        blank=True,
        null=True,
        verbose_name=_("لوگو"),
    )
    favicon = models.ImageField(
        upload_to='tenants/favicons/',
        blank=True,
        null=True,
        verbose_name=_("فاوآیکون"),
    )

    # Status & State
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
        verbose_name=_("وضعیت"),
    )
    status_changed_at = models.DateTimeField(
        blank=True,
        null=True,
        editable=False,
    )

    # Settings (JSON)
    _settings = models.JSONField(
        default=dict,
        blank=True,
        verbose_name=_("تنظیمات"),
        help_text=_("تنظیمات کارخانه (تم، محلی‌سازی، امنیت)"),
    )

    # Deletion
    deleted_at = models.DateTimeField(
        blank=True,
        null=True,
        editable=False,
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("کارخانه")
        verbose_name_plural = _("کارخانه‌ها")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['code']),
            models.Index(fields=['status']),
            models.Index(fields=['industry_type']),
        ]

    def __str__(self):
        return f"{self.name} ({self.code})"

    def get_settings(self):
        """Get merged settings (defaults + overrides)."""
        from django.conf import settings
        defaults = settings.FACTORYOS['DEFAULT_TENANT_SETTINGS'].copy()
        if self._settings:
            defaults.update(self._settings)
        return defaults

    def set_setting(self, key, value):
        """Set a single setting."""
        s = self._settings or {}
        s[key] = value
        self._settings = s
        self.save(update_fields=['_settings'])

    @property
    def tenant_url(self):
        if self.domain:
            return f"https://{self.domain}"
        return f"https://{self.slug}.factoryos.com"

    @property
    def is_active(self):
        return self.status == self.Status.ACTIVE

    @property
    def is_suspended(self):
        return self.status == self.Status.SUSPENDED


class TenantDomain(BaseModel):
    """Custom domain mapping for tenants."""

    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name='domains',
    )
    domain = models.CharField(
        max_length=255,
        unique=True,
        verbose_name=_("دامنه"),
    )
    is_primary = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)
    verified_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        verbose_name = _("دامنه کارخانه")
        verbose_name_plural = _("دامنه‌های کارخانه")

    def __str__(self):
        return self.domain
