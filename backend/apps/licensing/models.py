from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel, TenantAwareModel, NamedModel


class Plan(NamedModel):
    """Subscription plan template."""

    class BillingCycle(models.TextChoices):
        MONTHLY = 'monthly', _('ماهانه')
        ANNUAL = 'annual', _('ساالنه')
        CUSTOM = 'custom', _('سفارشی')

    billing_cycle = models.CharField(max_length=20, choices=BillingCycle.choices, default=BillingCycle.ANNUAL)
    monthly_price = models.DecimalField(max_digits=12, decimal_places=0, default=0)
    annual_price = models.DecimalField(max_digits=12, decimal_places=0, default=0)

    # Limits
    max_users = models.PositiveIntegerField(default=10)
    max_admins = models.PositiveIntegerField(default=2)
    max_storage_mb = models.PositiveIntegerField(default=1024)
    max_api_calls_per_day = models.PositiveIntegerField(default=10000)
    max_bandwidth_gb = models.PositiveIntegerField(default=10)

    # Features
    features = models.JSONField(default=dict, blank=True, verbose_name=_("قابلیت‌ها"))

    is_active = models.BooleanField(default=True)
    is_public = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = _("پلن")
        verbose_name_plural = _("پلن‌ها")

    def __str__(self):
        return self.name


class License(TenantAwareModel):
    """Active license for a tenant."""

    class LicenseStatus(models.TextChoices):
        ACTIVE = 'active', _('فعال')
        EXPIRED = 'expired', _('منقضی شده')
        SUSPENDED = 'suspended', _('تعلیق شده')
        GRACE = 'grace_period', _('مهلت پایان')
        CANCELLED = 'cancelled', _('لغو شده')

    plan = models.ForeignKey(Plan, on_delete=models.SET_NULL, null=True, related_name='licenses')
    start_date = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField()
    status = models.CharField(max_length=20, choices=LicenseStatus.choices, default=LicenseStatus.ACTIVE)
    auto_renew = models.BooleanField(default=False)
    is_trial = models.BooleanField(default=False)
    grace_period_days = models.PositiveIntegerField(default=5)

    # Override features for this specific license
    features_override = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = _("لایسنس")
        verbose_name_plural = _("لایسنس‌ها")

    def __str__(self):
        return f"{self.tenant.name} - {self.plan.name if self.plan else 'No Plan'}"

    @property
    def is_valid(self):
        if self.status == self.LicenseStatus.ACTIVE:
            return timezone.now() <= self.end_date
        if self.status == self.LicenseStatus.GRACE:
            grace_end = self.end_date + timezone.timedelta(days=self.grace_period_days)
            return timezone.now() <= grace_end
        return False

    @property
    def days_remaining(self):
        if self.end_date:
            remaining = (self.end_date - timezone.now()).days
            return max(0, remaining)
        return 0


class FeatureFlag(NamedModel):
    """System-defined feature flags."""

    class FlagStatus(models.TextChoices):
        ACTIVE = 'active', _('فعال')
        BETA = 'beta', _('بتا')
        PREVIEW = 'preview', _('پیش‌نمایش')
        HIDDEN = 'hidden', _('مخفی')
        DISABLED = 'disabled', _('غیرفعال')

    module = models.CharField(max_length=100, verbose_name=_("ماژول"))
    category = models.CharField(max_length=100, verbose_name=_("دسته"))
    default_status = models.CharField(max_length=20, choices=FlagStatus.choices, default=FlagStatus.DISABLED)
    dependencies = models.JSONField(default=list, blank=True, verbose_name=_("وابستگی‌ها"))
    tier = models.CharField(max_length=50, default='all', verbose_name=_("سطح دسترسی"))
    icon = models.CharField(max_length=50, blank=True, default='')

    class Meta:
        verbose_name = _("فیچر فلاگ")
        verbose_name_plural = _("فیچر فلاگ‌ها")

    def __str__(self):
        return f"{self.name} [{self.code}]"


class TenantFeatureOverride(models.Model):
    """Per-tenant feature flag override."""
    
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='feature_overrides')
    feature = models.ForeignKey(FeatureFlag, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=FeatureFlag.FlagStatus.choices)
    override_reason = models.CharField(max_length=255, blank=True, default='')
    expires_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['tenant', 'feature']
        verbose_name = _("تغییر وضعیت فیچر")
        verbose_name_plural = _("تغییر وضعیت فیچرها")
