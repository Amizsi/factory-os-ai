from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel, TenantAwareModel, NamedModel


class Role(TenantAwareModel, NamedModel):
    """Role definition with permissions."""
    
    is_system = models.BooleanField(default=False, verbose_name=_("سیستمی"))
    priority = models.PositiveIntegerField(default=0, verbose_name=_("اولویت"))
    is_default = models.BooleanField(default=False, verbose_name=_("پیش‌فرض"))

    class Meta:
        verbose_name = _("نقش")
        verbose_name_plural = _("نقش‌ها")
        unique_together = ['tenant', 'code']
        ordering = ['priority']

    def __str__(self):
        return f"{self.name} ({self.tenant.name})"


class Permission(models.Model):
    """System-defined permission."""
    
    code = models.CharField(max_length=100, unique=True, verbose_name=_("کد"))
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    description = models.TextField(blank=True, default='', verbose_name=_("توضیحات"))
    group = models.CharField(max_length=100, verbose_name=_("گروه"))
    module = models.CharField(max_length=100, verbose_name=_("ماژول"))
    is_system = models.BooleanField(default=True, verbose_name=_("سیستمی"))
    order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = _("مجوز")
        verbose_name_plural = _("مجوزها")
        ordering = ['group', 'order']

    def __str__(self):
        return f"{self.name} ({self.code})"


class RolePermission(models.Model):
    """Permission assigned to role."""
    
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='role_permissions')
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE)
    is_granted = models.BooleanField(default=True, verbose_name=_("مجاز"))
    is_denied = models.BooleanField(default=False, verbose_name=_("ممنوع"))

    class Meta:
        unique_together = ['role', 'permission']
        verbose_name = _("مجوز نقش")
        verbose_name_plural = _("مجوزهای نقش")


class UserPermissionOverride(models.Model):
    """Direct user permission override (bypasses role)."""
    
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='permission_overrides')
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE)
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE)
    is_granted = models.BooleanField(default=True)
    is_denied = models.BooleanField(default=False)

    class Meta:
        unique_together = ['user', 'tenant', 'permission']
