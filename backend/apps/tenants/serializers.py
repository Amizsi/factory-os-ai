from rest_framework import serializers
from .models import Tenant, TenantDomain


class TenantDomainSerializer(serializers.ModelSerializer):
    class Meta:
        model = TenantDomain
        fields = ['id', 'domain', 'is_primary', 'is_verified', 'verified_at']


class TenantListSerializer(serializers.ModelSerializer):
    """Compact serializer for list views."""
    user_count = serializers.SerializerMethodField()
    status_label = serializers.SerializerMethodField()

    class Meta:
        model = Tenant
        fields = [
            'id', 'name', 'code', 'slug', 'industry_type',
            'status', 'status_label', 'logo', 'created_at',
            'user_count',
        ]

    def get_user_count(self, obj):
        return obj.tenant_users.count()

    def get_status_label(self, obj):
        return obj.get_status_display()


class TenantDetailSerializer(serializers.ModelSerializer):
    """Full serializer for detail views."""
    domains = TenantDomainSerializer(many=True, read_only=True)
    status_label = serializers.SerializerMethodField()
    settings = serializers.JSONField(source='_settings', read_only=True)

    class Meta:
        model = Tenant
        fields = [
            'id', 'name', 'code', 'slug', 'industry_type',
            'domain', 'logo', 'favicon',
            'status', 'status_label', 'status_changed_at',
            'settings', 'domains',
            'created_at', 'updated_at',
        ]

    def get_status_label(self, obj):
        return obj.get_status_display()


class TenantCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a new tenant."""
    admin_email = serializers.EmailField(write_only=True)
    admin_name = serializers.CharField(max_length=255, write_only=True)

    class Meta:
        model = Tenant
        fields = [
            'name', 'code', 'slug', 'industry_type',
            'domain', 'admin_email', 'admin_name',
        ]

    def validate_code(self, value):
        if Tenant.objects.filter(code=value).exists():
            raise serializers.ValidationError("این کد قبلاً ثبت شده است")
        return value

    def validate_slug(self, value):
        if Tenant.objects.filter(slug=value).exists():
            raise serializers.ValidationError("این شناسه قبلاً ثبت شده است")
        return value

    def create(self, validated_data):
        admin_email = validated_data.pop('admin_email')
        admin_name = validated_data.pop('admin_name')
        
        tenant = Tenant.objects.create(**validated_data)
        
        # Create default admin user for this tenant
        from apps.accounts.models import User, TenantUser
        from apps.roles.models import Role
        
        admin_user, _ = User.objects.get_or_create(
            email=admin_email,
            defaults={'full_name': admin_name, 'is_active': True}
        )
        
        owner_role, _ = Role.objects.get_or_create(
            tenant=tenant,
            code='factory_owner',
            defaults={'name': 'مدیر کارخانه', 'is_system': True}
        )
        
        TenantUser.objects.create(
            tenant=tenant,
            user=admin_user,
            role=owner_role,
        )
        
        return tenant


class TenantUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tenant
        fields = [
            'name', 'code', 'slug', 'industry_type',
            'domain', 'logo', 'favicon', '_settings',
        ]


class TenantSettingsSerializer(serializers.Serializer):
    """Serializer for tenant settings."""
    theme = serializers.DictField(required=False)
    localization = serializers.DictField(required=False)
    features = serializers.DictField(required=False)
