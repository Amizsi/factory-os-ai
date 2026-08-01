from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel, NamedModel, OrderedModel


class OrganizationalUnit(TenantAwareModel, NamedModel, OrderedModel):
    """Tree-structured organizational hierarchy."""

    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='children',
        verbose_name=_("والد"),
    )

    class UnitType(models.TextChoices):
        COMPANY = 'company', _('شرکت')
        DEPARTMENT = 'department', _('دپارتمان')
        UNIT = 'unit', _('واحد')
        SECTION = 'section', _('بخش')
        TEAM = 'team', _('تیم')

    unit_type = models.CharField(
        max_length=20,
        choices=UnitType.choices,
        default=UnitType.DEPARTMENT,
        verbose_name=_("نوع"),
    )
    manager = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='managed_units',
        verbose_name=_("مدیر"),
    )
    path = models.CharField(max_length=500, blank=True, default='', db_index=True,
                           help_text="Materialized path for efficient tree queries")
    level = models.PositiveIntegerField(default=0, db_index=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = _("واحد سازمانی")
        verbose_name_plural = _("واحدهای سازمانی")
        ordering = ['level', 'order']

    def __str__(self):
        return f"{'─' * self.level} {self.name}"

    def save(self, *args, **kwargs):
        if self.parent:
            self.level = self.parent.level + 1
            self.path = f"{self.parent.path}/{self.code}" if self.parent.path else self.code
        else:
            self.level = 0
            self.path = self.code
        super().save(*args, **kwargs)

    def get_ancestors(self):
        if not self.path:
            return OrganizationalUnit.objects.none()
        codes = self.path.split('/')[:-1]
        return OrganizationalUnit.objects.filter(code__in=codes)

    def get_descendants(self, include_self=False):
        qs = OrganizationalUnit.objects.filter(path__startswith=self.path)
        if not include_self:
            qs = qs.exclude(id=self.id)
        return qs


class Position(TenantAwareModel, NamedModel):
    """Job position within an organizational unit."""

    unit = models.ForeignKey(
        OrganizationalUnit,
        on_delete=models.CASCADE,
        related_name='positions',
        verbose_name=_("واحد سازمانی"),
    )
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='positions',
        verbose_name=_("کاربر"),
    )
    is_lead = models.BooleanField(default=False, verbose_name=_("سرپرست"))
    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = _("سمت")
        verbose_name_plural = _("سمت‌ها")

    def __str__(self):
        return f"{self.name} - {self.unit.name}"
