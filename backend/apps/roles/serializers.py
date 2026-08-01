from rest_framework import serializers
from .models import Role, Permission, RolePermission, UserPermissionOverride


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ['id', 'code', 'name', 'description', 'group', 'module', 'order']


class PermissionGroupSerializer(serializers.Serializer):
    group = serializers.CharField()
    permissions = PermissionSerializer(many=True)


class RoleListSerializer(serializers.ModelSerializer):
    user_count = serializers.SerializerMethodField()
    permission_count = serializers.SerializerMethodField()

    class Meta:
        model = Role
        fields = ['id', 'name', 'code', 'description', 'is_system',
                  'priority', 'is_default', 'user_count', 'permission_count']

    def get_user_count(self, obj):
        return obj.tenant_users.count()

    def get_permission_count(self, obj):
        return obj.role_permissions.count()


class RoleDetailSerializer(serializers.ModelSerializer):
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = Role
        fields = ['id', 'name', 'code', 'description', 'is_system',
                  'priority', 'is_default', 'permissions']

    def get_permissions(self, obj):
        rps = obj.role_permissions.select_related('permission')
        return [{
            'id': rp.permission.id,
            'code': rp.permission.code,
            'name': rp.permission.name,
            'is_granted': rp.is_granted,
            'is_denied': rp.is_denied,
        } for rp in rps]


class RoleCreateSerializer(serializers.ModelSerializer):
    permission_ids = serializers.ListField(child=serializers.UUIDField(), write_only=True, required=False)

    class Meta:
        model = Role
        fields = ['name', 'code', 'description', 'priority', 'is_default', 'permission_ids']

    def create(self, data):
        permission_ids = data.pop('permission_ids', [])
        from apps.core.middlewares.tenant import get_current_tenant
        tenant = get_current_tenant()
        role = Role.objects.create(tenant=tenant, **data)
        for pid in permission_ids:
            RolePermission.objects.create(role=role, permission_id=pid)
        return role


class RolePermissionUpdateSerializer(serializers.Serializer):
    permission_id = serializers.UUIDField()
    is_granted = serializers.BooleanField(default=True)
    is_denied = serializers.BooleanField(default=False)
