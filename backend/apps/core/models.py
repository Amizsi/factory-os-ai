"""
FactoryOS Core — Base Models

Provides:
- BaseModel: UUID PK + created_at/updated_at
- TimeStampedModel: + deleted_at (soft delete)
- TenantAwareModel: + tenant_id FK
- BaseManager: soft-delete aware
"""

import uuid
from django.db import models
from django.utils import timezone
from django.contrib.postgres.indexes import GinIndex


class BaseModelManager(models.Manager):
    """Manager that excludes soft-deleted records by default."""

    def get_queryset(self):
        qs = super().get_queryset()
        if hasattr(self.model, "deleted_at"):
            qs = qs.filter(deleted_at__isnull=True)
        return qs

    def with_deleted(self):
        return super().get_queryset()

    def deleted_only(self):
        qs = super().get_queryset()
        if hasattr(self.model, "deleted_at"):
            qs = qs.filter(deleted_at__isnull=False)
        return qs


class BaseModel(models.Model):
    """Abstract base model with UUID PK and timestamps."""

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        db_index=True,
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
    )
    updated_at = models.DateTimeField(auto_now=True)

    objects = BaseModelManager()

    class Meta:
        abstract = True
        ordering = ['-created_at']

    def __str__(self):
        return str(self.id)


class TimeStampedModel(BaseModel):
    """Adds soft-delete capability."""

    deleted_at = models.DateTimeField(
        null=True,
        blank=True,
        editable=False,
    )

    objects = BaseModelManager()

    class Meta:
        abstract = True
        ordering = ['-created_at']

    def soft_delete(self):
        self.deleted_at = timezone.now()
        self.save(update_fields=['deleted_at', 'updated_at'])

    def restore(self):
        self.deleted_at = None
        self.save(update_fields=['deleted_at', 'updated_at'])

    @property
    def is_deleted(self):
        return self.deleted_at is not None


class TenantAwareModel(TimeStampedModel):
    """Base model for all tenant-scoped data."""

    tenant = models.ForeignKey(
        'tenants.Tenant',
        on_delete=models.CASCADE,
        related_name='%(app_label)s_%(class)s_set',
        db_index=True,
    )

    objects = BaseModelManager()

    class Meta:
        abstract = True
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not hasattr(self, 'tenant') or self.tenant_id is None:
            from apps.core.middlewares.tenant import get_current_tenant
            tenant = get_current_tenant()
            if tenant:
                self.tenant = tenant
        super().save(*args, **kwargs)


class NamedModel(models.Model):
    """Adds name, code, and description fields."""

    name = models.CharField(max_length=255, verbose_name="نام")
    code = models.SlugField(
        max_length=100,
        unique=True,
        verbose_name="کد",
        help_text="Unique identifier used in API and URLs",
    )
    description = models.TextField(
        blank=True,
        default='',
        verbose_name="توضیحات",
    )

    class Meta:
        abstract = True

    def __str__(self):
        return self.name


class StatusModel(models.Model):
    """Adds status field with common choices."""

    class StatusChoices(models.TextChoices):
        ACTIVE = 'active', 'فعال'
        INACTIVE = 'inactive', 'غیرفعال'
        PENDING = 'pending', 'در انتظار'
        SUSPENDED = 'suspended', 'تعلیق شده'
        ARCHIVED = 'archived', 'بایگانی شده'
        DELETED = 'deleted', 'حذف شده'

    status = models.CharField(
        max_length=20,
        choices=StatusChoices.choices,
        default=StatusChoices.ACTIVE,
        db_index=True,
        verbose_name="وضعیت",
    )

    class Meta:
        abstract = True

    @property
    def is_active(self):
        return self.status == self.StatusChoices.ACTIVE

    @property
    def status_label(self):
        return self.StatusChoices(self.status).label if self.status else ''


class OrderedModel(models.Model):
    """Adds ordering position."""

    order = models.PositiveIntegerField(
        default=0,
        db_index=True,
        verbose_name="ترتیب",
    )

    class Meta:
        abstract = True
        ordering = ['order', 'name']
