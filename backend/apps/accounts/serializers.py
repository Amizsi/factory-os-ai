from rest_framework import serializers
from .models import User, TenantUser, UserSession, LoginHistory


class UserListSerializer(serializers.ModelSerializer):
    role_name = serializers.SerializerMethodField()
    status_label = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'email', 'full_name', 'phone', 'avatar',
                  'is_active', 'is_locked', 'is_superuser',
                  'mfa_enabled', 'last_login', 'date_joined',
                  'role_name', 'status_label']

    def get_role_name(self, obj):
        tu = obj.tenant_users.first()
        return tu.role.name if tu and tu.role else '-'

    def get_status_label(self, obj):
        if obj.is_locked: return 'قفل شده'
        if not obj.is_active: return 'غیرفعال'
        return 'فعال'


class UserDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email', 'phone', 'full_name', 'avatar',
                  'is_active', 'is_locked', 'mfa_enabled', 'mfa_method',
                  'timezone', 'language',
                  'last_login', 'last_login_ip', 'date_joined',
                  'password_changed_at', 'password_expire_at']


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    tenant_id = serializers.UUIDField(write_only=True)
    role_id = serializers.UUIDField(write_only=True, required=False)

    class Meta:
        model = User
        fields = ['email', 'full_name', 'phone', 'password',
                  'tenant_id', 'role_id', 'is_active']

    def create(self, data):
        tenant_id = data.pop('tenant_id')
        role_id = data.pop('role_id', None)
        password = data.pop('password')
        
        user = User.objects.create_user(**data, password=password)
        
        from apps.tenants.models import Tenant
        from apps.roles.models import Role
        
        tenant = Tenant.objects.get(id=tenant_id)
        role = None
        if role_id:
            role = Role.objects.get(id=role_id)
        
        TenantUser.objects.create(tenant=tenant, user=user, role=role)
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()
    remember_device = serializers.BooleanField(default=False)
    device_fingerprint = serializers.CharField(required=False, default='')
    device_name = serializers.CharField(required=False, default='')


class MFASerializer(serializers.Serializer):
    code = serializers.CharField(max_length=10)
    session_id = serializers.UUIDField(required=False)
    method = serializers.ChoiceField(
        choices=['totp', 'email', 'sms', 'recovery']
    )


class MFASetupSerializer(serializers.Serializer):
    method = serializers.ChoiceField(choices=['totp', 'email', 'sms'])
    email = serializers.EmailField(required=False)
    phone = serializers.CharField(required=False)


class MFASetupResponseSerializer(serializers.Serializer):
    secret = serializers.CharField()
    qr_code = serializers.CharField()
    recovery_codes = serializers.ListField(child=serializers.CharField())


class PasswordChangeSerializer(serializers.Serializer):
    current_password = serializers.CharField()
    new_password = serializers.CharField(min_length=8)
    confirm_password = serializers.CharField()

    def validate(self, data):
        if data['new_password'] != data['confirm_password']:
            raise serializers.ValidationError("رمزهای عبور مطابقت ندارند")
        return data


class PasswordResetSerializer(serializers.Serializer):
    email = serializers.EmailField()


class SessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSession
        fields = ['id', 'device_name', 'device_type', 'ip_address',
                  'location', 'is_trusted', 'is_active',
                  'last_activity', 'created_at', 'expires_at']


class LoginHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = LoginHistory
        fields = ['id', 'email_attempted', 'result', 'ip_address',
                  'user_agent', 'location', 'fail_reason', 'created_at']
