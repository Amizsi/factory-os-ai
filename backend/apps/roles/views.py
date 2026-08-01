from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.conf import settings

from .models import Role, Permission, RolePermission
from .engine import PermissionEngine
from .serializers import (
    RoleListSerializer, RoleDetailSerializer, RoleCreateSerializer,
    PermissionSerializer, PermissionGroupSerializer,
    RolePermissionUpdateSerializer,
)
from apps.core.permissions import IsSuperAdmin, IsTenantAdmin


class RoleViewSet(viewsets.ModelViewSet):
    """Role management API."""
    
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    search_fields = ['name', 'code', 'description']

    def get_serializer_class(self):
        if self.action == 'list':
            return RoleListSerializer
        elif self.action == 'create':
            return RoleCreateSerializer
        return RoleDetailSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_super_admin:
            return Role.objects.all()
        tenant_ids = user.tenant_users.values_list('tenant_id', flat=True)
        return Role.objects.filter(tenant_id__in=tenant_ids)

    @action(detail=True, methods=['post'])
    def update_permissions(self, request, pk=None):
        role = self.get_object()
        serializer = RolePermissionUpdateSerializer(data=request.data, many=True)
        serializer.is_valid(raise_exception=True)
        
        role.role_permissions.all().delete()
        for item in serializer.validated_data:
            RolePermission.objects.create(
                role=role,
                permission_id=item['permission_id'],
                is_granted=item['is_granted'],
                is_denied=item['is_denied'],
            )
        
        # Invalidate permission cache
        from apps.accounts.models import TenantUser
        for tu in TenantUser.objects.filter(role=role):
            PermissionEngine.invalidate_cache(tu.user_id, tu.tenant_id)
        
        return Response({'status': 'permissions updated'})

    @action(detail=True, methods=['get'])
    def permissions(self, request, pk=None):
        role = self.get_object()
        rps = role.role_permissions.select_related('permission')
        data = [{
            'id': rp.permission.id,
            'code': rp.permission.code,
            'name': rp.permission.name,
            'group': rp.permission.group,
            'module': rp.permission.module,
            'is_granted': rp.is_granted,
            'is_denied': rp.is_denied,
        } for rp in rps]
        return Response(data)


class PermissionViewSet(viewsets.ReadOnlyModelViewSet):
    """Permission catalog API."""
    queryset = Permission.objects.filter(is_system=True)
    serializer_class = PermissionSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['group', 'module']
    search_fields = ['name', 'code', 'description']

    @action(detail=False, methods=['get'])
    def groups(self, request):
        perms = self.get_queryset().order_by('group', 'order')
        groups = {}
        for p in perms:
            groups.setdefault(p.group, []).append(PermissionSerializer(p).data)
        data = [{'group': g, 'permissions': perms} for g, perms in groups.items()]
        return Response(data)


class PermissionSeeder:
    """Seed default permissions into the database."""

    PERMISSIONS = [
        # (code, name, group, module)
        ('tenant:view', 'مشاهده کارخانه‌ها', 'مدیریت کارخانه', 'tenants'),
        ('tenant:create', 'ایجاد کارخانه', 'مدیریت کارخانه', 'tenants'),
        ('tenant:edit', 'ویرایش کارخانه', 'مدیریت کارخانه', 'tenants'),
        ('tenant:delete', 'حذف کارخانه', 'مدیریت کارخانه', 'tenants'),
        ('tenant:suspend', 'تعلیق کارخانه', 'مدیریت کارخانه', 'tenants'),
        
        ('user:view', 'مشاهده کاربران', 'مدیریت کاربران', 'accounts'),
        ('user:create', 'ایجاد کاربر', 'مدیریت کاربران', 'accounts'),
        ('user:edit', 'ویرایش کاربر', 'مدیریت کاربران', 'accounts'),
        ('user:delete', 'حذف کاربر', 'مدیریت کاربران', 'accounts'),
        ('user:lock', 'قفل/رفع قفل کاربر', 'مدیریت کاربران', 'accounts'),
        ('user:reset_password', 'تنظیم مجدد رمز', 'مدیریت کاربران', 'accounts'),
        ('user:invite', 'دعوت کاربر', 'مدیریت کاربران', 'accounts'),
        
        ('role:view', 'مشاهده نقش‌ها', 'مدیریت نقش‌ها', 'roles'),
        ('role:create', 'ایجاد نقش', 'مدیریت نقش‌ها', 'roles'),
        ('role:edit', 'ویرایش نقش', 'مدیریت نقش‌ها', 'roles'),
        ('role:delete', 'حذف نقش', 'مدیریت نقش‌ها', 'roles'),
        ('role:assign_permissions', 'اختصاص مجوز', 'مدیریت نقش‌ها', 'roles'),
        
        ('settings:view', 'مشاهده تنظیمات', 'تنظیمات', 'settings'),
        ('settings:edit', 'ویرایش تنظیمات', 'تنظیمات', 'settings'),
        ('settings:security', 'تنظیمات امنیتی', 'تنظیمات', 'settings'),
        ('settings:branding', 'تنظیمات ظاهری', 'تنظیمات', 'settings'),
        ('settings:localization', 'محلی‌سازی', 'تنظیمات', 'settings'),
        
        ('security:view', 'مشاهده امنیت', 'امنیت', 'security'),
        ('security:edit_policy', 'ویرایش خط مشی', 'امنیت', 'security'),
        ('security:manage_ip', 'مدیریت IP', 'امنیت', 'security'),
        ('security:manage_2fa', 'مدیریت ۲FA', 'امنیت', 'security'),
        
        ('audit:view', 'مشاهده لاگ', 'حسابرسی', 'audit'),
        ('audit:export', 'خروجی لاگ', 'حسابرسی', 'audit'),
        ('audit:delete', 'حذف لاگ', 'حسابرسی', 'audit'),
        
        ('monitor:view', 'مشاهده مانیتورینگ', 'مانیتورینگ', 'monitoring'),
        ('monitor:alerts', 'مدیریت هشدارها', 'مانیتورینگ', 'monitoring'),
        
        ('api:view_keys', 'مشاهده کلیدها', 'API', 'api_gateway'),
        ('api:create_key', 'ایجاد کلید', 'API', 'api_gateway'),
        ('api:revoke_key', 'ابطال کلید', 'API', 'api_gateway'),
        ('api:manage_rate', 'مدیریت نرخ', 'API', 'api_gateway'),
        
        ('backup:view', 'مشاهده بک‌آپ', 'بک‌آپ', 'backup'),
        ('backup:create', 'ایجاد بک‌آپ', 'بک‌آپ', 'backup'),
        ('backup:restore', 'بازیابی بک‌آپ', 'بک‌آپ', 'backup'),
        ('backup:configure', 'تنظیمات بک‌آپ', 'بک‌آپ', 'backup'),
        
        ('support:tickets', 'مدیریت تیکت‌ها', 'پشتیبانی', 'support'),
        ('support:kb', 'مدیریت دانشنامه', 'پشتیبانی', 'support'),
        
        ('module:view', 'مشاهده ماژول‌ها', 'ماژول‌ها', 'licensing'),
        ('module:toggle', 'فعال/غیرفعال ماژول', 'ماژول‌ها', 'licensing'),
        
        ('org:view', 'مشاهده سازمان', 'سازمان', 'organization'),
        ('org:edit', 'ویرایش سازمان', 'سازمان', 'organization'),
    ]

    @classmethod
    def seed(cls):
        from .models import Permission
        created = 0
        for code, name, group, module in cls.PERMISSIONS:
            _, is_new = Permission.objects.get_or_create(
                code=code,
                defaults={
                    'name': name,
                    'group': group,
                    'module': module,
                    'is_system': True,
                }
            )
            if is_new:
                created += 1
        return created
