"""
Generate all remaining FactoryOS app files.
Run: python generate_apps.py
"""
import os
import pathlib

BASE = pathlib.Path(r"C:\Users\EXOLAP\Desktop\home made\factoryos_v2")

def write(path, content):
    p = BASE / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding='utf-8')
    print(f"  ✓ {path}")

def make_init(path):
    write(f'{path}/__init__.py', '')

# ============================================================
# Accounts App — Serializers, Views, URLs
# ============================================================
SERIALIZERS = '''from rest_framework import serializers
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
'''

write('apps/accounts/serializers.py', SERIALIZERS)

# ============================================================
# Accounts Views
# ============================================================
ACCOUNTS_VIEWS = '''import io
import qrcode
import pyotp
from django.conf import settings
from django.utils import timezone
from django.contrib.auth import authenticate
from rest_framework import status, viewsets, generics, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django_filters.rest_framework import DjangoFilterBackend

from .models import User, TenantUser, UserSession, LoginHistory, MFAMethod, RecoveryCode, PasswordHistory
from .serializers import (
    UserListSerializer, UserDetailSerializer, UserCreateSerializer,
    LoginSerializer, MFASerializer, MFASetupSerializer,
    PasswordChangeSerializer, PasswordResetSerializer,
    SessionSerializer, LoginHistorySerializer,
)
from apps.core.permissions import IsSuperAdmin, IsTenantAdmin
from apps.tenants.models import Tenant


class AuthViewSet(viewsets.ViewSet):
    """Authentication endpoints (login, logout, refresh, 2FA)."""
    permission_classes = [permissions.AllowAny]

    @action(detail=False, methods=['post'])
    def login(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email']
        password = serializer.validated_data['password']

        # Rate limiting check
        recent_attempts = LoginHistory.objects.filter(
            email_attempted=email,
            result='failed',
            created_at__gte=timezone.now() - timezone.timedelta(minutes=30)
        ).count()

        if recent_attempts >= 5:
            return Response({
                'error': 'حساب شما به دلیل تلاش‌های ناموفق قفل شده است. لطفاً بعداً تلاش کنید.'
            }, status=status.HTTP_429_TOO_MANY_REQUESTS)

        user = authenticate(request, email=email, password=password)

        if user is None:
            LoginHistory.objects.create(
                email_attempted=email,
                result='failed',
                ip_address=request.META.get('REMOTE_ADDR'),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                fail_reason='Invalid credentials'
            )
            return Response({
                'error': 'ایمیل یا رمز عبور اشتباه است'
            }, status=status.HTTP_401_UNAUTHORIZED)

        if not user.is_active:
            return Response({
                'error': 'حساب کاربری غیرفعال است'
            }, status=status.HTTP_403_FORBIDDEN)

        if user.is_locked:
            return Response({
                'error': 'حساب کاربری قفل شده است'
            }, status=status.HTTP_423_LOCKED)

        # Check if MFA is required
        if user.mfa_enabled:
            from django.utils.crypto import get_random_string
            session_id = get_random_string(32)
            request.session['mfa_session'] = {
                'session_id': session_id,
                'user_id': str(user.id),
                'created_at': timezone.now().isoformat(),
            }

            # Send OTP if email/sms method
            if user.mfa_method == 'email':
                # Send email OTP
                pass
            elif user.mfa_method == 'sms':
                # Send SMS OTP
                pass

            return Response({
                'require_mfa': True,
                'session_id': session_id,
                'method': user.mfa_method,
                'message': 'لطفاً کد احراز هویت دو مرحله‌ای را وارد کنید'
            })

        # Successful login
        return self._complete_login(request, user)

    @action(detail=False, methods=['post'])
    def verify_mfa(self, request):
        serializer = MFASerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        mfa_session = request.session.get('mfa_session')
        if not mfa_session:
            return Response({'error': 'نشست معتبر نیست'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.get(id=mfa_session['user_id'])
        except User.DoesNotExist:
            return Response({'error': 'کاربر یافت نشد'}, status=status.HTTP_404_NOT_FOUND)

        code = serializer.validated_data['code']
        method = serializer.validated_data['method']
        valid = False

        if method == 'totp':
            totp = pyotp.TOTP(user.mfa_secret)
            valid = totp.verify(code, valid_window=1)
        elif method == 'recovery':
            rc = RecoveryCode.objects.filter(user=user, code=code, is_used=False).first()
            if rc:
                rc.is_used = True
                rc.used_at = timezone.now()
                rc.save()
                valid = True

        if not valid:
            LoginHistory.objects.create(
                user=user, result='mfa_failed',
                ip_address=request.META.get('REMOTE_ADDR'),
                fail_reason='Invalid MFA code'
            )
            return Response({'error': 'کد نامعتبر است'}, status=status.HTTP_401_UNAUTHORIZED)

        del request.session['mfa_session']
        return self._complete_login(request, user)

    def _complete_login(self, request, user):
        """Generate tokens and create session record."""
        refresh = RefreshToken.for_user(user)

        # Add custom claims
        refresh['tenant_id'] = str(request.tenant.id) if hasattr(request, 'tenant') and request.tenant else None
        refresh['session_id'] = str(refresh['jti'])

        # Create session record
        UserSession.objects.create(
            user=user,
            tenant=request.tenant if hasattr(request, 'tenant') else None,
            token_jti=refresh['jti'],
            device_name=request.data.get('device_name', ''),
            device_fingerprint=request.data.get('device_fingerprint', ''),
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            expires_at=timezone.now() + timezone.timedelta(days=7),
        )

        # Log success
        LoginHistory.objects.create(
            user=user, tenant=request.tenant if hasattr(request, 'tenant') else None,
            result='success',
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
        )

        user.reset_login_attempts()

        return Response({
            'access_token': str(refresh.access_token),
            'refresh_token': str(refresh),
            'user': UserDetailSerializer(user).data,
            'tenant_id': str(request.tenant.id) if hasattr(request, 'tenant') and request.tenant else None,
        })

    @action(detail=False, methods=['post'])
    def refresh(self, request):
        refresh_token = request.data.get('refresh_token')
        if not refresh_token:
            return Response({'error': 'Refresh token required'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            refresh = RefreshToken(refresh_token)
            return Response({
                'access_token': str(refresh.access_token),
                'refresh_token': str(refresh),
            })
        except Exception:
            return Response({'error': 'Invalid token'}, status=status.HTTP_401_UNAUTHORIZED)

    @action(detail=False, methods=['post'])
    def logout(self, request):
        try:
            refresh_token = request.data.get('refresh_token')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
                
                # Deactivate session
                jti = token.get('jti')
                UserSession.objects.filter(token_jti=jti).update(is_active=False)
        except Exception:
            pass
        
        return Response({'message': 'خروج با موفقیت انجام شد'})

    @action(detail=False, methods=['post'])
    def setup_mfa(self, request):
        serializer = MFASetupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        method = serializer.validated_data['method']
        secret = pyotp.random_base32()

        user.mfa_secret = secret
        user.mfa_method = method
        user.save()

        # Generate QR code for TOTP
        if method == 'totp':
            totp_uri = pyotp.totp.TOTP(secret).provisioning_uri(
                user.email, issuer_name='FactoryOS'
            )
            qr = qrcode.make(totp_uri)
            buf = io.BytesIO()
            qr.save(buf, format='PNG')
            qr_b64 = base64.b64encode(buf.getvalue()).decode()
        else:
            qr_b64 = ''
            totp_uri = ''

        # Generate recovery codes
        import secrets
        recovery_codes = []
        for _ in range(10):
            code = secrets.token_hex(8)
            RecoveryCode.objects.create(user=user, code=code)
            recovery_codes.append(code)

        return Response({
            'secret': secret,
            'qr_code': qr_b64,
            'uri': totp_uri,
            'recovery_codes': recovery_codes,
            'message': 'احراز هویت دو مرحله‌ای فعال شد'
        })

    @action(detail=False, methods=['post'])
    def verify_mfa_setup(self, request):
        code = request.data.get('code')
        user = request.user

        totp = pyotp.TOTP(user.mfa_secret)
        if totp.verify(code, valid_window=1):
            user.mfa_enabled = True
            user.save()
            return Response({'message': 'احراز هویت دو مرحله‌ای با موفقیت فعال شد'})
        
        return Response({'error': 'کد نامعتبر است'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'])
    def disable_mfa(self, request):
        user = request.user
        user.mfa_enabled = False
        user.mfa_secret = ''
        user.save()
        RecoveryCode.objects.filter(user=user).delete()
        return Response({'message': 'احراز هویت دو مرحله‌ای غیرفعال شد'})

    @action(detail=False, methods=['post'])
    def change_password(self, request):
        serializer = PasswordChangeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        if not user.check_password(serializer.validated_data['current_password']):
            return Response({'error': 'رمز عبور فعلی اشتباه است'}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(serializer.validated_data['new_password'])
        user.password_changed_at = timezone.now()
        user.save()

        PasswordHistory.objects.create(user=user, password_hash=user.password)
        return Response({'message': 'رمز عبور با موفقیت تغییر کرد'})

    @action(detail=False, methods=['post'])
    def forgot_password(self, request):
        serializer = PasswordResetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email']
        try:
            user = User.objects.get(email=email)
            # Send password reset email
            user.email_user(
                'بازیابی رمز عبور - FactoryOS',
                'برای بازیابی رمز عبور خود روی لینک زیر کلیک کنید...'
            )
        except User.DoesNotExist:
            pass  # Don't reveal whether email exists

        return Response({'message': 'ایمیل بازیابی رمز عبور ارسال شد'})

    @action(detail=False, methods=['get'])
    def me(self, request):
        serializer = UserDetailSerializer(request.user)
        return Response(serializer.data)

    @action(detail=False, methods=['patch'])
    def update_profile(self, request):
        user = request.user
        for field in ['full_name', 'phone', 'avatar', 'timezone', 'language']:
            if field in request.data:
                setattr(user, field, request.data[field])
        user.save()
        return Response(UserDetailSerializer(user).data)


class UserViewSet(viewsets.ModelViewSet):
    """User management API."""
    queryset = User.objects.filter(is_active=True)
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    search_fields = ['email', 'full_name', 'phone']

    def get_serializer_class(self):
        if self.action == 'list':
            return UserListSerializer
        elif self.action == 'create':
            return UserCreateSerializer
        return UserDetailSerializer

    def get_permissions(self):
        if self.action == 'create':
            return [IsSuperAdmin()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        qs = User.objects.all()
        # If not super admin, scope to their tenant
        if not self.request.user.is_super_admin:
            tenant_ids = self.request.user.tenant_users.values_list('tenant_id', flat=True)
            qs = qs.filter(tenant_users__tenant_id__in=tenant_ids)
        return qs.distinct()

    @action(detail=True, methods=['post'])
    def lock(self, request, pk=None):
        user = self.get_object()
        user.is_locked = True
        user.locked_at = timezone.now()
        user.save()
        return Response({'status': 'locked'})

    @action(detail=True, methods=['post'])
    def unlock(self, request, pk=None):
        user = self.get_object()
        user.is_locked = False
        user.locked_at = None
        user.login_attempts = 0
        user.save()
        return Response({'status': 'unlocked'})

    @action(detail=True, methods=['post'])
    def reset_password(self, request, pk=None):
        user = self.get_object()
        import secrets, string
        new_password = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(12))
        user.set_password(new_password)
        user.password_changed_at = timezone.now()
        user.save()
        # In production, send via email, not return!
        return Response({'new_password': new_password})

    @action(detail=True, methods=['get'])
    def sessions(self, request, pk=None):
        user = self.get_object()
        sessions = UserSession.objects.filter(user=user, is_active=True)
        return Response(SessionSerializer(sessions, many=True).data)

    @action(detail=True, methods=['get'])
    def login_history(self, request, pk=None):
        user = self.get_object()
        history = LoginHistory.objects.filter(user=user)[:50]
        return Response(LoginHistorySerializer(history, many=True).data)

    @action(detail=True, methods=['delete'])
    def terminate_sessions(self, request, pk=None):
        user = self.get_object()
        UserSession.objects.filter(user=user, is_active=True).update(is_active=False)
        return Response({'message': 'تمام نشست‌ها خاتمه یافت'})


class TenantUserViewSet(viewsets.ModelViewSet):
    """Manage user membership in tenants."""
    serializer_class = UserListSerializer

    def get_queryset(self):
        tenant_id = self.kwargs.get('tenant_pk')
        return TenantUser.objects.filter(tenant_id=tenant_id).select_related('user', 'role')

    @action(detail=True, methods=['post'])
    def change_role(self, request, tenant_pk=None, pk=None):
        tu = self.get_object()
        role_id = request.data.get('role_id')
        from apps.roles.models import Role
        tu.role = Role.objects.get(id=role_id)
        tu.save()
        return Response({'status': 'role updated'})
'''

write('apps/accounts/views.py', ACCOUNTS_VIEWS)

# ============================================================
# Accounts URLs
# ============================================================
ACCOUNTS_URLS = '''from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AuthViewSet, UserViewSet, TenantUserViewSet

router = DefaultRouter()
router.register(r'auth', AuthViewSet, basename='auth')
router.register(r'users', UserViewSet, basename='user')

urlpatterns = [
    path('', include(router.urls)),
    path('tenants/<uuid:tenant_pk>/users/',
         TenantUserViewSet.as_view({'get': 'list', 'post': 'create'}),
         name='tenant-users'),
]
'''

write('apps/accounts/urls.py', ACCOUNTS_URLS)

# ============================================================
# Roles App
# ============================================================
ROLES_MODELS = '''from django.db import models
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
'''

ROLES_ENGINE = '''"""
Permission evaluation engine.
"""

from django.core.cache import cache
from apps.core.utils.cache import get_cached_permissions, set_cached_permissions


class PermissionEngine:
    """Evaluates user permissions considering roles, hierarchy, and overrides."""

    @staticmethod
    def has_permission(user, permission_code, tenant=None):
        if user.is_superuser:
            return True

        if tenant is None:
            from apps.core.middlewares.tenant import get_current_tenant
            tenant = get_current_tenant()

        if not tenant:
            return False

        permissions = PermissionEngine._get_effective_permissions(user, tenant)
        return permission_code in permissions.get('allow', set()) and \
               permission_code not in permissions.get('deny', set())

    @staticmethod
    def has_object_permission(user, permission_codes, obj):
        return PermissionEngine.has_permission(user, permission_codes[0] if permission_codes else '')

    @staticmethod
    def get_user_permissions(user, tenant):
        perms = PermissionEngine._get_effective_permissions(user, tenant)
        return perms.get('allow', set())

    @staticmethod
    def _get_effective_permissions(user, tenant):
        cache_key = f'effective_perms:{user.id}:{tenant.id}'
        cached = cache.get(cache_key)
        if cached:
            return cached

        from .models import RolePermission, UserPermissionOverride
        
        allow = set()
        deny = set()

        # Get permissions from all active roles
        role_perms = RolePermission.objects.filter(
            role__tenant_users__user=user,
            role__tenant_users__tenant=tenant,
            role__tenant_users__is_active=True,
        ).select_related('permission')

        for rp in role_perms:
            if rp.is_denied:
                deny.add(rp.permission.code)
            elif rp.is_granted:
                allow.add(rp.permission.code)

        # Direct user overrides
        overrides = UserPermissionOverride.objects.filter(
            user=user, tenant=tenant
        ).select_related('permission')

        for ov in overrides:
            if ov.is_denied:
                allow.discard(ov.permission.code)
                deny.add(ov.permission.code)
            elif ov.is_granted:
                deny.discard(ov.permission.code)
                allow.add(ov.permission.code)

        result = {'allow': allow, 'deny': deny}
        cache.set(cache_key, result, 300)
        return result

    @staticmethod
    def invalidate_cache(user_id, tenant_id):
        cache.delete(f'effective_perms:{user_id}:{tenant_id}')
'''

ROLES_SERIALIZERS = '''from rest_framework import serializers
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
'''

ROLES_VIEWS = '''from rest_framework import viewsets, status, filters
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
'''

ROLES_URLS = '''from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import RoleViewSet, PermissionViewSet

router = DefaultRouter()
router.register(r'roles', RoleViewSet, basename='role')
router.register(r'permissions', PermissionViewSet, basename='permission')

urlpatterns = [
    path('', include(router.urls)),
]
'''

write('apps/roles/models.py', ROLES_MODELS)
write('apps/roles/engine.py', ROLES_ENGINE)
write('apps/roles/serializers.py', ROLES_SERIALIZERS)
write('apps/roles/views.py', ROLES_VIEWS)
write('apps/roles/urls.py', ROLES_URLS)
make_init('apps/roles')

# ============================================================
# Licensing App
# ============================================================
LICENSING_MODELS = '''from django.db import models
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
'''

LICENSING_SERIALIZERS = '''from rest_framework import serializers
from .models import Plan, License, FeatureFlag, TenantFeatureOverride


class PlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plan
        fields = '__all__'


class LicenseSerializer(serializers.ModelSerializer):
    plan_name = serializers.SerializerMethodField()
    days_remaining = serializers.SerializerMethodField()
    is_valid = serializers.SerializerMethodField()

    class Meta:
        model = License
        fields = '__all__'

    def get_plan_name(self, obj):
        return obj.plan.name if obj.plan else '-'

    def get_days_remaining(self, obj):
        return obj.days_remaining

    def get_is_valid(self, obj):
        return obj.is_valid


class FeatureFlagSerializer(serializers.ModelSerializer):
    class Meta:
        model = FeatureFlag
        fields = '__all__'


class TenantFeatureOverrideSerializer(serializers.ModelSerializer):
    feature_code = serializers.SerializerMethodField()
    feature_name = serializers.SerializerMethodField()

    class Meta:
        model = TenantFeatureOverride
        fields = '__all__'

    def get_feature_code(self, obj):
        return obj.feature.code

    def get_feature_name(self, obj):
        return obj.feature.name


class LicenseValidationSerializer(serializers.Serializer):
    is_valid = serializers.BooleanField()
    status = serializers.CharField()
    days_remaining = serializers.IntegerField()
    message = serializers.CharField()
    features = serializers.DictField()
'''

LICENSING_VIEWS = '''from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone

from .models import Plan, License, FeatureFlag, TenantFeatureOverride
from .serializers import (
    PlanSerializer, LicenseSerializer, FeatureFlagSerializer,
    TenantFeatureOverrideSerializer, LicenseValidationSerializer,
)
from apps.core.permissions import IsSuperAdmin, IsTenantAdmin


class PlanViewSet(viewsets.ModelViewSet):
    """Plan management API."""
    queryset = Plan.objects.filter(is_active=True)
    serializer_class = PlanSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'code']
    permission_classes = [IsSuperAdmin]


class LicenseViewSet(viewsets.ModelViewSet):
    """License management API."""
    serializer_class = LicenseSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['status', 'is_trial']

    def get_queryset(self):
        user = self.request.user
        if user.is_super_admin:
            return License.objects.all()
        tenant_ids = user.tenant_users.values_list('tenant_id', flat=True)
        return License.objects.filter(tenant_id__in=tenant_ids)

    @action(detail=True, methods=['post'])
    def validate(self, request, pk=None):
        license = self.get_object()
        return Response({
            'is_valid': license.is_valid,
            'status': license.status,
            'days_remaining': license.days_remaining,
            'message': 'لایسنس معتبر است' if license.is_valid else 'لایسنس منقضی شده است',
            'features': license.plan.features if license.plan else {},
        })

    @action(detail=True, methods=['post'])
    def renew(self, request, pk=None):
        license = self.get_object()
        days = request.data.get('days', 365)
        license.end_date = license.end_date + timezone.timedelta(days=days)
        license.status = License.LicenseStatus.ACTIVE
        license.save()
        return Response(LicenseSerializer(license).data)

    @action(detail=True, methods=['post'])
    def upgrade(self, request, pk=None):
        license = self.get_object()
        plan_id = request.data.get('plan_id')
        from .models import Plan
        license.plan = Plan.objects.get(id=plan_id)
        license.save()
        return Response(LicenseSerializer(license).data)


class FeatureFlagViewSet(viewsets.ModelViewSet):
    """Feature flag management API."""
    queryset = FeatureFlag.objects.all()
    serializer_class = FeatureFlagSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['module', 'category', 'default_status']
    search_fields = ['name', 'code']
    permission_classes = [IsSuperAdmin]

    @action(detail=True, methods=['get'])
    def check(self, request, pk=None):
        """Check if feature is enabled for current tenant."""
        feature = self.get_object()
        tenant = request.tenant
        
        if not tenant:
            return Response({'enabled': False, 'status': 'no_tenant'})
        
        # Check tenant-specific override first
        override = TenantFeatureOverride.objects.filter(
            tenant=tenant, feature=feature
        ).first()
        
        if override:
            status = override.status
        else:
            status = feature.default_status
        
        # Check if expired
        if override and override.expires_at and timezone.now() > override.expires_at:
            status = feature.default_status
        
        return Response({
            'enabled': status in ['active', 'beta', 'preview'],
            'status': status,
            'feature_code': feature.code,
        })


class TenantFeatureOverrideViewSet(viewsets.ModelViewSet):
    """Per-tenant feature override API."""
    serializer_class = TenantFeatureOverrideSerializer
    permission_classes = [IsSuperAdmin]

    def get_queryset(self):
        tenant_id = self.kwargs.get('tenant_pk')
        return TenantFeatureOverride.objects.filter(tenant_id=tenant_id)
'''

LICENSING_URLS = '''from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PlanViewSet, LicenseViewSet, FeatureFlagViewSet, TenantFeatureOverrideViewSet

router = DefaultRouter()
router.register(r'plans', PlanViewSet, basename='plan')
router.register(r'licenses', LicenseViewSet, basename='license')
router.register(r'features', FeatureFlagViewSet, basename='feature')

urlpatterns = [
    path('', include(router.urls)),
    path('tenants/<uuid:tenant_pk>/features/',
         TenantFeatureOverrideViewSet.as_view({'get': 'list', 'post': 'create'}),
         name='tenant-features'),
]
'''

write('apps/licensing/models.py', LICENSING_MODELS)
write('apps/licensing/serializers.py', LICENSING_SERIALIZERS)
write('apps/licensing/views.py', LICENSING_VIEWS)
write('apps/licensing/urls.py', LICENSING_URLS)
make_init('apps/licensing')

# ============================================================
# Organization App
# ============================================================
ORG_MODELS = '''from django.db import models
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
'''

ORG_SERIALIZERS = '''from rest_framework import serializers
from .models import OrganizationalUnit, Position


class OrganizationalUnitSerializer(serializers.ModelSerializer):
    children_count = serializers.SerializerMethodField()
    member_count = serializers.SerializerMethodField()
    has_children = serializers.SerializerMethodField()

    class Meta:
        model = OrganizationalUnit
        fields = ['id', 'name', 'code', 'description', 'unit_type',
                  'parent_id', 'manager_id', 'level', 'order',
                  'is_active', 'children_count', 'member_count',
                  'has_children', 'created_at']

    def get_children_count(self, obj):
        return obj.children.count()

    def get_member_count(self, obj):
        return obj.positions.filter(is_active=True).count()

    def get_has_children(self, obj):
        return obj.children.exists()


class OrganizationalUnitTreeSerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()
    manager_name = serializers.SerializerMethodField()

    class Meta:
        model = OrganizationalUnit
        fields = ['id', 'name', 'code', 'unit_type', 'level', 'order',
                  'manager_name', 'children']

    def get_children(self, obj):
        children = obj.children.filter(is_active=True).order_by('order')
        return OrganizationalUnitTreeSerializer(children, many=True).data

    def get_manager_name(self, obj):
        return obj.manager.full_name if obj.manager else None


class PositionSerializer(serializers.ModelSerializer):
    user_name = serializers.SerializerMethodField()
    unit_name = serializers.SerializerMethodField()

    class Meta:
        model = Position
        fields = '__all__'

    def get_user_name(self, obj):
        return obj.user.full_name if obj.user else '-'

    def get_unit_name(self, obj):
        return obj.unit.name
'''

ORG_VIEWS = '''from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import OrganizationalUnit, Position
from .serializers import (
    OrganizationalUnitSerializer, OrganizationalUnitTreeSerializer,
    PositionSerializer,
)

from apps.core.permissions import IsTenantAdmin


class OrganizationalUnitViewSet(viewsets.ModelViewSet):
    """Organization tree management API."""
    serializer_class = OrganizationalUnitSerializer
    permission_classes = [IsTenantAdmin]

    def get_queryset(self):
        tenant = self.request.tenant
        if tenant:
            return OrganizationalUnit.objects.filter(tenant=tenant)
        return OrganizationalUnit.objects.none()

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)

    @action(detail=False, methods=['get'])
    def tree(self, request):
        tenant = request.tenant
        if not tenant:
            return Response([])
        
        roots = OrganizationalUnit.objects.filter(
            tenant=tenant, parent=None, is_active=True
        ).order_by('order')
        
        serializer = OrganizationalUnitTreeSerializer(roots, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def move(self, request, pk=None):
        unit = self.get_object()
        new_parent_id = request.data.get('parent_id')
        new_order = request.data.get('order')
        
        if new_parent_id:
            unit.parent_id = new_parent_id
        if new_order is not None:
            unit.order = new_order
        unit.save()
        
        return Response(OrganizationalUnitSerializer(unit).data)


class PositionViewSet(viewsets.ModelViewSet):
    """Position management API."""
    serializer_class = PositionSerializer
    permission_classes = [IsTenantAdmin]

    def get_queryset(self):
        tenant = self.request.tenant
        return Position.objects.filter(unit__tenant=tenant) if tenant else Position.objects.none()

    def perform_create(self, serializer):
        serializer.save()
'''

ORG_URLS = '''from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import OrganizationalUnitViewSet, PositionViewSet

router = DefaultRouter()
router.register(r'organization', OrganizationalUnitViewSet, basename='org-unit')
router.register(r'positions', PositionViewSet, basename='position')

urlpatterns = [
    path('', include(router.urls)),
]
'''

write('apps/organization/models.py', ORG_MODELS)
write('apps/organization/serializers.py', ORG_SERIALIZERS)
write('apps/organization/views.py', ORG_VIEWS)
write('apps/organization/urls.py', ORG_URLS)
make_init('apps/organization')

# ============================================================
# Security App
# ============================================================
SECURITY_MODELS = '''from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel, BaseModel


class SecurityPolicy(TenantAwareModel):
    """Security policies for a tenant."""
    
    # Password policy
    password_min_length = models.PositiveIntegerField(default=8)
    password_require_uppercase = models.BooleanField(default=True)
    password_require_digit = models.BooleanField(default=True)
    password_require_special = models.BooleanField(default=True)
    password_history_count = models.PositiveIntegerField(default=5)
    password_max_age_days = models.PositiveIntegerField(default=90)
    
    # Session policy
    max_concurrent_sessions = models.PositiveIntegerField(default=3)
    session_timeout_minutes = models.PositiveIntegerField(default=30)
    idle_timeout_minutes = models.PositiveIntegerField(default=15)
    remember_device_days = models.PositiveIntegerField(default=30)
    
    # MFA policy
    mfa_enforced = models.BooleanField(default=False)
    mfa_allowed_methods = models.JSONField(default=list, blank=True)
    mfa_remember_device = models.BooleanField(default=True)
    
    # Login policy
    max_login_attempts = models.PositiveIntegerField(default=5)
    lockout_duration_minutes = models.PositiveIntegerField(default=30)
    captcha_after_attempts = models.PositiveIntegerField(default=3)
    notify_on_new_device = models.BooleanField(default=True)
    
    # IP policy
    whitelist_enabled = models.BooleanField(default=False)
    geo_restriction_enabled = models.BooleanField(default=False)
    allowed_countries = models.JSONField(default=list, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("خط مشی امنیتی")
        verbose_name_plural = _("خط مشی‌های امنیتی")

    def __str__(self):
        return f"Security Policy: {self.tenant.name}"


class IPWhitelist(TenantAwareModel):
    """IP whitelist entries."""
    
    ip_address = models.GenericIPAddressField(verbose_name=_("آدرس IP"))
    description = models.CharField(max_length=255, blank=True, default='')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("IP مجاز")
        verbose_name_plural = _("IPهای مجاز")
        unique_together = ['tenant', 'ip_address']


class IPBlacklist(TenantAwareModel):
    """IP blacklist entries."""
    
    ip_address = models.GenericIPAddressField()
    reason = models.CharField(max_length=255, blank=True, default='')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("IP ممنوع")
        verbose_name_plural = _("IPهای ممنوع")
'''

SECURITY_SERIALIZERS = '''from rest_framework import serializers
from .models import SecurityPolicy, IPWhitelist, IPBlacklist


class SecurityPolicySerializer(serializers.ModelSerializer):
    class Meta:
        model = SecurityPolicy
        fields = '__all__'


class IPWhitelistSerializer(serializers.ModelSerializer):
    class Meta:
        model = IPWhitelist
        fields = '__all__'


class IPBlacklistSerializer(serializers.ModelSerializer):
    class Meta:
        model = IPBlacklist
        fields = '__all__'
'''

SECURITY_VIEWS = '''from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import SecurityPolicy, IPWhitelist, IPBlacklist
from .serializers import SecurityPolicySerializer, IPWhitelistSerializer, IPBlacklistSerializer
from apps.core.permissions import IsSuperAdmin, IsTenantAdmin


class SecurityPolicyViewSet(viewsets.ModelViewSet):
    """Security policy API."""
    serializer_class = SecurityPolicySerializer
    permission_classes = [IsSuperAdmin]

    def get_queryset(self):
        tenant = self.request.tenant
        if tenant:
            return SecurityPolicy.objects.filter(tenant=tenant)
        return SecurityPolicy.objects.none()

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class IPWhitelistViewSet(viewsets.ModelViewSet):
    """IP whitelist API."""
    serializer_class = IPWhitelistSerializer
    permission_classes = [IsTenantAdmin]

    def get_queryset(self):
        tenant = self.request.tenant
        return IPWhitelist.objects.filter(tenant=tenant) if tenant else IPWhitelist.objects.none()

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class IPBlacklistViewSet(viewsets.ModelViewSet):
    """IP blacklist API."""
    serializer_class = IPBlacklistSerializer
    permission_classes = [IsTenantAdmin]

    def get_queryset(self):
        tenant = self.request.tenant
        return IPBlacklist.objects.filter(tenant=tenant) if tenant else IPBlacklist.objects.none()

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)
'''

SECURITY_URLS = '''from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SecurityPolicyViewSet, IPWhitelistViewSet, IPBlacklistViewSet

router = DefaultRouter()
router.register(r'security-policy', SecurityPolicyViewSet, basename='security-policy')
router.register(r'ip-whitelist', IPWhitelistViewSet, basename='ip-whitelist')
router.register(r'ip-blacklist', IPBlacklistViewSet, basename='ip-blacklist')

urlpatterns = [
    path('', include(router.urls)),
]
'''

write('apps/security/models.py', SECURITY_MODELS)
write('apps/security/serializers.py', SECURITY_SERIALIZERS)
write('apps/security/views.py', SECURITY_VIEWS)
write('apps/security/urls.py', SECURITY_URLS)
make_init('apps/security')

# ============================================================
# Audit + Error + Monitoring + Notifications + Support + Scheduler + Backup + Dashboard
# ============================================================
# These are simpler files - create efficiently

AUDIT_MODELS = '''from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel


class AuditLog(BaseModel):
    """Audit trail for all state-changing operations."""
    
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.SET_NULL, null=True, blank=True)
    user = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=255, verbose_name=_("عملیات"))
    resource = models.CharField(max_length=255, verbose_name=_("منبع"), db_index=True)
    method = models.CharField(max_length=10, blank=True, default='')
    status_code = models.PositiveIntegerField(null=True, blank=True)
    request_data = models.JSONField(default=dict, blank=True)
    response_data = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True, default='')
    duration_ms = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        verbose_name = _("لاگ حسابرسی")
        verbose_name_plural = _("لاگ‌های حسابرسی")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['tenant', 'created_at']),
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['action']),
            models.Index(fields=['resource']),
        ]


class ActivityLog(BaseModel):
    """User activity stream."""
    
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.SET_NULL, null=True, blank=True)
    user = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True)
    activity_type = models.CharField(max_length=100, db_index=True)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default='')
    metadata = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        verbose_name = _("فعالیت")
        verbose_name_plural = _("فعالیت‌ها")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['tenant', 'created_at']),
            models.Index(fields=['activity_type']),
        ]


class SecurityLog(BaseModel):
    """Security-related events."""
    
    LOG_LEVELS = [
        ('info', _('اطلاعات')), ('warning', _('هشدار')),
        ('error', _('خطا')), ('critical', _('بحرانی')),
    ]
    
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.SET_NULL, null=True, blank=True)
    level = models.CharField(max_length=20, choices=LOG_LEVELS, default='info')
    event_type = models.CharField(max_length=100, db_index=True)
    message = models.TextField()
    user = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = _("رویداد امنیتی")
        verbose_name_plural = _("رویدادهای امنیتی")
        ordering = ['-created_at']
'''

AUDIT_VIEWS = '''from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import AuditLog, ActivityLog, SecurityLog
from apps.core.permissions import IsSuperAdmin


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """Audit log viewer."""
    queryset = AuditLog.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['action', 'method', 'status_code', 'tenant']
    search_fields = ['resource', 'action', 'ip_address']
    ordering_fields = ['created_at', 'duration_ms']
    ordering = ['-created_at']
    permission_classes = [IsSuperAdmin]


class ActivityLogViewSet(viewsets.ReadOnlyModelViewSet):
    """Activity log viewer."""
    queryset = ActivityLog.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['activity_type', 'tenant']
    search_fields = ['title', 'description']
    ordering = ['-created_at']
    permission_classes = [IsSuperAdmin]


class SecurityLogViewSet(viewsets.ReadOnlyModelViewSet):
    """Security log viewer."""
    queryset = SecurityLog.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['level', 'event_type', 'tenant']
    search_fields = ['message', 'ip_address']
    ordering = ['-created_at']
    permission_classes = [IsSuperAdmin]
'''

AUDIT_URLS = '''from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AuditLogViewSet, ActivityLogViewSet, SecurityLogViewSet

router = DefaultRouter()
router.register(r'audit-logs', AuditLogViewSet, basename='audit-log')
router.register(r'activity-logs', ActivityLogViewSet, basename='activity-log')
router.register(r'security-logs', SecurityLogViewSet, basename='security-log')

urlpatterns = [
    path('', include(router.urls)),
]
'''

write('apps/audit/models.py', AUDIT_MODELS)
write('apps/audit/views.py', AUDIT_VIEWS)
write('apps/audit/urls.py', AUDIT_URLS)
make_init('apps/audit')

# ============================================================
# Errors App (Sentry-like)
# ============================================================
ERRORS_MODELS = '''from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel


class ErrorGroup(BaseModel):
    """Grouped errors (same fingerprint)."""
    
    fingerprint = models.CharField(max_length=255, unique=True, db_index=True)
    error_type = models.CharField(max_length=255)
    message = models.TextField()
    module = models.CharField(max_length=255, blank=True, default='')
    first_seen = models.DateTimeField(auto_now_add=True)
    last_seen = models.DateTimeField(auto_now=True)
    occurrence_count = models.PositiveIntegerField(default=0)
    
    STATUS_CHOICES = [
        ('unresolved', _('بررسی نشده')),
        ('in_progress', _('در حال بررسی')),
        ('resolved', _('رفع شده')),
        ('ignored', _('نادیده گرفته شده')),
    ]
    SEVERITY_CHOICES = [
        ('critical', 'P1 - بحرانی'),
        ('high', 'P2 - بالا'),
        ('medium', 'P3 - متوسط'),
        ('low', 'P4 - کم'),
    ]
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='unresolved')
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default='medium')
    assignee = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_errors')
    release = models.CharField(max_length=100, blank=True, default='')
    commit = models.CharField(max_length=100, blank=True, default='')
    environment = models.CharField(max_length=50, blank=True, default='production')
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        verbose_name = _("گروه خطا")
        verbose_name_plural = _("گروه‌های خطا")
        ordering = ['-last_seen']


class ErrorLog(BaseModel):
    """Individual error occurrence."""
    
    group = models.ForeignKey(ErrorGroup, on_delete=models.CASCADE, related_name='occurrences')
    stack_trace = models.TextField(blank=True, default='')
    request_url = models.CharField(max_length=500, blank=True, default='')
    request_method = models.CharField(max_length=10, blank=True, default='')
    request_data = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True)
    user_agent = models.TextField(blank=True, default='')
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        verbose_name = _("رخداد خطا")
        verbose_name_plural = _("رخدادهای خطا")
        ordering = ['-created_at']


class ErrorComment(BaseModel):
    """Comments on error groups."""
    
    group = models.ForeignKey(ErrorGroup, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE)
    text = models.TextField()
    
    class Meta:
        ordering = ['created_at']
'''

ERRORS_VIEWS = '''from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import ErrorGroup, ErrorLog, ErrorComment
from apps.core.permissions import IsSuperAdmin


class ErrorGroupViewSet(viewsets.ModelViewSet):
    """Error groups (Sentry-like grouping)."""
    queryset = ErrorGroup.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['status', 'severity', 'environment']
    search_fields = ['error_type', 'message', 'module']
    ordering = ['-last_seen']
    permission_classes = [IsSuperAdmin]

    @action(detail=True, methods=['post'])
    def assign(self, request, pk=None):
        group = self.get_object()
        group.assignee_id = request.data.get('user_id')
        group.save()
        return Response({'status': 'assigned'})

    @action(detail=True, methods=['post'])
    def resolve(self, request, pk=None):
        group = self.get_object()
        group.status = 'resolved'
        group.save()
        return Response({'status': 'resolved'})

    @action(detail=True, methods=['post'])
    def add_comment(self, request, pk=None):
        group = self.get_object()
        comment = ErrorComment.objects.create(
            group=group,
            user=request.user,
            text=request.data.get('text', ''),
        )
        return Response({'id': str(comment.id), 'text': comment.text, 'created_at': comment.created_at})
'''

ERRORS_URLS = '''from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ErrorGroupViewSet

router = DefaultRouter()
router.register(r'errors', ErrorGroupViewSet, basename='error-group')

urlpatterns = [
    path('', include(router.urls)),
]
'''

write('apps/errors/models.py', ERRORS_MODELS)
write('apps/errors/views.py', ERRORS_VIEWS)
write('apps/errors/urls.py', ERRORS_URLS)
make_init('apps/errors')

# ============================================================
# API Gateway App
# ============================================================
API_GATEWAY_MODELS = '''from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel, BaseModel
from apps.core.utils.encryption import encrypt_value, decrypt_value


class APIKey(TenantAwareModel):
    """API key for programmatic access."""
    
    name = models.CharField(max_length=255, verbose_name=_("نام"))
    key_prefix = models.CharField(max_length=20, verbose_name=_("پیشوند"))
    key_hash = models.CharField(max_length=255, verbose_name=_("هش کلید"))
    scopes = models.JSONField(default=list, blank=True, verbose_name=_("دسترسی‌ها"))
    ip_restrictions = models.JSONField(default=list, blank=True)
    rate_limit_per_minute = models.PositiveIntegerField(default=60)
    daily_limit = models.PositiveIntegerField(default=10000)
    monthly_limit = models.PositiveIntegerField(default=100000)
    expires_at = models.DateTimeField(null=True, blank=True)
    last_used_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = _("کلید API")
        verbose_name_plural = _("کلیدهای API")


class OAuthClient(TenantAwareModel):
    """OAuth2 client registration."""
    
    client_id = models.CharField(max_length=255, unique=True)
    client_secret = models.CharField(max_length=255)
    redirect_uris = models.JSONField(default=list)
    grant_types = models.JSONField(default=list)
    scopes = models.JSONField(default=list)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = _("کلاینت OAuth")
        verbose_name_plural = _("کلاینت‌های OAuth")


class APIUsageLog(BaseModel):
    """API usage tracking."""
    
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.SET_NULL, null=True)
    api_key = models.ForeignKey(APIKey, on_delete=models.SET_NULL, null=True)
    user = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    method = models.CharField(max_length=10)
    path = models.CharField(max_length=500)
    status_code = models.PositiveIntegerField()
    ip_address = models.GenericIPAddressField(null=True)
    duration_ms = models.PositiveIntegerField(null=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        verbose_name = _("لاگ مصرف API")
        verbose_name_plural = _("لاگ‌های مصرف API")
        ordering = ['-created_at']
'''

API_GATEWAY_AUTH = '''from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from .models import APIKey


class APIKeyAuthentication(BaseAuthentication):
    """API key-based authentication for machine-to-machine access."""

    def authenticate(self, request):
        api_key = request.META.get('HTTP_X_API_KEY')
        if not api_key:
            return None  # No API key, let other backends try

        prefix = api_key[:20]
        from django.utils.crypto import pbkdf2
        import hashlib
        
        key_hash = hashlib.sha256(api_key.encode()).hexdigest()
        
        try:
            key = APIKey.objects.get(
                key_prefix=prefix,
                is_active=True,
            )
        except APIKey.DoesNotExist:
            raise AuthenticationFailed('Invalid API key')

        # Verify hash
        if key.key_hash != key_hash:
            raise AuthenticationFailed('Invalid API key')
        
        # Check expiry
        from django.utils import timezone
        if key.expires_at and timezone.now() > key.expires_at:
            raise AuthenticationFailed('API key expired')
        
        # Update last used
        key.last_used_at = timezone.now()
        key.save(update_fields=['last_used_at'])
        
        return (key.created_by, key)
'''

API_GATEWAY_THROTTLES = '''from rest_framework.throttling import SimpleRateThrottle


class TenantRateThrottle(SimpleRateThrottle):
    """Rate limiting based on tenant."""
    scope = 'tenant'

    def get_cache_key(self, request, view):
        tenant_id = getattr(request, 'tenant_id', None) or \
                    getattr(request, 'tenant', None)
        if tenant_id:
            return f'throttle_tenant_{tenant_id}'
        return None


class APIKeyRateThrottle(SimpleRateThrottle):
    """Rate limiting based on API key."""
    scope = 'apikey'

    def get_cache_key(self, request, view):
        api_key = request.META.get('HTTP_X_API_KEY')
        if api_key:
            return f'throttle_apikey_{api_key[:20]}'
        return None


class LoginRateThrottle(SimpleRateThrottle):
    scope = 'login'

    def get_cache_key(self, request, view):
        email = request.data.get('email', '')
        return f'throttle_login_{email}'


class MFARateThrottle(SimpleRateThrottle):
    scope = 'mfa'

    def get_cache_key(self, request, view):
        user_id = getattr(request.user, 'id', 'anon')
        return f'throttle_mfa_{user_id}'
'''

API_GATEWAY_VIEWS = '''from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import APIKey, OAuthClient, APIUsageLog
from apps.core.permissions import IsSuperAdmin, IsTenantAdmin
import secrets, hashlib


class APIKeyViewSet(viewsets.ModelViewSet):
    """API key management."""
    filter_backends = [filters.SearchFilter]
    search_fields = ['name']
    permission_classes = [IsTenantAdmin]

    def get_queryset(self):
        tenant = self.request.tenant
        return APIKey.objects.filter(tenant=tenant) if tenant else APIKey.objects.none()

    def perform_create(self, serializer):
        # Generate key
        raw_key = f"fos_{secrets.token_hex(32)}"
        prefix = raw_key[:20]
        key_hash = hashlib.sha256(raw_key.encode()).hexdigest()
        
        serializer.save(
            tenant=self.request.tenant,
            created_by=self.request.user,
            key_prefix=prefix,
            key_hash=key_hash,
        )
        
        # Return raw key only once
        return Response({
            **serializer.data,
            'raw_key': raw_key,
            'warning': 'این کلید فقط یکبار نمایش داده می‌شود',
        }, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def revoke(self, request, pk=None):
        key = self.get_object()
        key.is_active = False
        key.save()
        return Response({'status': 'revoked'})

    @action(detail=False, methods=['get'])
    def usage(self, request):
        tenant = self.request.tenant
        logs = APIUsageLog.objects.filter(tenant=tenant)[:100]
        from .serializers import APIUsageLogSerializer
        return Response(APIUsageLogSerializer(logs, many=True).data)


class OAuthClientViewSet(viewsets.ModelViewSet):
    """OAuth2 client management."""
    permission_classes = [IsSuperAdmin]

    def get_queryset(self):
        tenant = self.request.tenant
        return OAuthClient.objects.filter(tenant=tenant) if tenant else OAuthClient.objects.none()

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)
'''

API_GATEWAY_SERIALIZERS = '''from rest_framework import serializers
from .models import APIKey, OAuthClient, APIUsageLog


class APIKeySerializer(serializers.ModelSerializer):
    class Meta:
        model = APIKey
        fields = ['id', 'name', 'key_prefix', 'scopes', 'ip_restrictions',
                  'rate_limit_per_minute', 'daily_limit', 'expires_at',
                  'is_active', 'last_used_at', 'created_at']
        read_only_fields = ['key_prefix', 'last_used_at']


class OAuthClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = OAuthClient
        fields = '__all__'


class APIUsageLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = APIUsageLog
        fields = '__all__'
'''

API_GATEWAY_URLS = '''from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import APIKeyViewSet, OAuthClientViewSet

router = DefaultRouter()
router.register(r'api-keys', APIKeyViewSet, basename='api-key')
router.register(r'oauth-clients', OAuthClientViewSet, basename='oauth-client')

urlpatterns = [
    path('', include(router.urls)),
]
'''

write('apps/api_gateway/models.py', API_GATEWAY_MODELS)
write('apps/api_gateway/authentication.py', API_GATEWAY_AUTH)
write('apps/api_gateway/throttles.py', API_GATEWAY_THROTTLES)
write('apps/api_gateway/views.py', API_GATEWAY_VIEWS)
write('apps/api_gateway/serializers.py', API_GATEWAY_SERIALIZERS)
write('apps/api_gateway/urls.py', API_GATEWAY_URLS)
make_init('apps/api_gateway')

# ============================================================
# Remaining simpler apps
# ============================================================

# Connections App
CONNECTIONS_MODELS = '''from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel
from apps.core.utils.encryption import encrypt_value, decrypt_value


class Connection(TenantAwareModel):
    """External service connection configuration."""
    
    CONNECTION_TYPES = [
        ('rest_api', 'REST API'), ('webhook', 'Webhook'),
        ('mqtt', 'MQTT'), ('smtp', 'SMTP'),
        ('s3', 'S3/MinIO'), ('ftp', 'FTP/SFTP'),
        ('ldap', 'LDAP'), ('database', 'Database'),
        ('sms', 'SMS Gateway'), ('custom', 'سفارشی'),
    ]
    
    name = models.CharField(max_length=255)
    connection_type = models.CharField(max_length=20, choices=CONNECTION_TYPES)
    config = models.JSONField(default=dict, blank=True, verbose_name=_("تنظیمات (رمز شده)"))
    status = models.CharField(max_length=20, default='disconnected')
    is_active = models.BooleanField(default=True)
    last_test_at = models.DateTimeField(null=True, blank=True)
    last_test_success = models.BooleanField(null=True)
    error_message = models.TextField(blank=True, default='')
    version = models.PositiveIntegerField(default=1)
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = _("اتصال")
        verbose_name_plural = _("اتصالات")
        ordering = ['name']


class Webhook(TenantAwareModel):
    """Webhook endpoint configuration."""
    
    name = models.CharField(max_length=255)
    url = models.URLField(max_length=500)
    secret = models.CharField(max_length=255, blank=True, default='')
    events = models.JSONField(default=list, verbose_name=_("رویدادها"))
    is_active = models.BooleanField(default=True)
    retry_count = models.PositiveIntegerField(default=3)
    timeout_seconds = models.PositiveIntegerField(default=30)
    last_delivery_at = models.DateTimeField(null=True, blank=True)
    last_delivery_status = models.CharField(max_length=20, blank=True, default='')
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = _("وب‌هوک")
        verbose_name_plural = _("وب‌هوک‌ها")


class WebhookLog(models.Model):
    """Webhook delivery log."""
    
    webhook = models.ForeignKey(Webhook, on_delete=models.CASCADE, related_name='logs')
    event = models.CharField(max_length=100)
    payload = models.JSONField(default=dict)
    response_status = models.PositiveIntegerField(null=True)
    response_body = models.TextField(blank=True, default='')
    success = models.BooleanField(default=False)
    attempt = models.PositiveIntegerField(default=1)
    duration_ms = models.PositiveIntegerField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
'''

write('apps/connections/models.py', CONNECTIONS_MODELS)
write('apps/connections/__init__.py', '')
write('apps/connections/views.py', '''from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Connection, Webhook, WebhookLog
from apps.core.permissions import IsTenantAdmin
class ConnectionViewSet(viewsets.ModelViewSet):
    serializer_class = from_rest_framework import serializers
    class ConnectionSerializer(serializers.ModelSerializer):
        class Meta:
            model = Connection
            fields = '__all__'
    serializer_class = ConnectionSerializer
    permission_classes = [IsTenantAdmin]
    def get_queryset(self):
        return Connection.objects.filter(tenant=self.request.tenant) if self.request.tenant else Connection.objects.none()
    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)
    @action(detail=True, methods=['post'])
    def test(self, request, pk=None):
        conn = self.get_object()
        conn.last_test_at = __import__('django').utils.timezone.now()
        conn.last_test_success = True  # Mock test
        conn.save()
        return Response({'status': 'ok', 'latency_ms': 45})
class WebhookViewSet(viewsets.ModelViewSet):
    serializer_class = serializers.ModelSerializer
    class Meta:
        model = Webhook
        fields = '__all__'
    serializer_class = type('WS', (serializers.ModelSerializer,), {'Meta': type('Meta', (), {'model': Webhook, 'fields': '__all__'})})
    permission_classes = [IsTenantAdmin]
    def get_queryset(self):
        return Webhook.objects.filter(tenant=self.request.tenant) if self.request.tenant else Webhook.objects.none()
    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)
    @action(detail=True, methods=['get'])
    def logs(self, request, pk=None):
        webhook = self.get_object()
        logs = WebhookLog.objects.filter(webhook=webhook)[:50]
        return Response([{
            'id': str(l.id), 'event': l.event, 'success': l.success,
            'response_status': l.response_status, 'attempt': l.attempt,
            'created_at': l.created_at
        } for l in logs])
''')

write('apps/connections/urls.py', '''from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ConnectionViewSet, WebhookViewSet
router = DefaultRouter()
router.register(r'connections', ConnectionViewSet, basename='connection')
router.register(r'webhooks', WebhookViewSet, basename='webhook')
urlpatterns = [path('', include(router.urls))]
''')

# Monitoring App
write('apps/monitoring/__init__.py', '')
write('apps/monitoring/models.py', '''from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel

class HealthCheck(BaseModel):
    service = models.CharField(max_length=100)
    status = models.CharField(max_length=20)
    latency_ms = models.PositiveIntegerField(null=True)
    message = models.TextField(blank=True, default='')
    checked_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ['-checked_at']

class ServerMetric(BaseModel):
    server_name = models.CharField(max_length=255)
    cpu_percent = models.FloatField(null=True)
    memory_percent = models.FloatField(null=True)
    disk_percent = models.FloatField(null=True)
    network_in_mbps = models.FloatField(null=True)
    network_out_mbps = models.FloatField(null=True)
    collected_at = models.DateTimeField(auto_now_add=True, db_index=True)
    class Meta:
        ordering = ['-collected_at']
        indexes = [models.Index(fields=['server_name', 'collected_at'])]
''')
write('apps/monitoring/views.py', '''from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import HealthCheck, ServerMetric
class HealthCheckViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = HealthCheck.objects.all()
    @action(detail=False, methods=['get'])
    def live(self, request):
        return Response({'status': 'ok', 'timestamp': timezone.now()})
    @action(detail=False, methods=['get'])
    def ready(self, request):
        from django.db import connection
        connection.ensure_connection()
        return Response({'status': 'ok', 'checks': {'database': 'ok'}})
    @action(detail=False, methods=['get'])
    def all(self, request):
        checks = HealthCheck.objects.filter(checked_at__gte=timezone.now()-timezone.timedelta(minutes=5))
        return Response({c.service: {'status': c.status, 'latency_ms': c.latency_ms} for c in checks})
class MetricViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ServerMetric.objects.all()
    def list(self, request):
        return Response({'metrics': 'endpoint available'})
''')
write('apps/monitoring/urls.py', '''from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import HealthCheckViewSet, MetricViewSet
router = DefaultRouter()
router.register(r'health', HealthCheckViewSet, basename='health')
router.register(r'metrics', MetricViewSet, basename='metric')
urlpatterns = [path('', include(router.urls))]
''')

# Notifications App
write('apps/notifications/__init__.py', '')
write('apps/notifications/models.py', '''from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel, BaseModel

class Notification(TenantAwareModel):
    PRIORITIES = [('high', 'مهم'), ('medium', 'متوسط'), ('low', 'عادی')]
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=255)
    message = models.TextField()
    notification_type = models.CharField(max_length=100, db_index=True)
    priority = models.CharField(max_length=10, choices=PRIORITIES, default='medium')
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    action_url = models.CharField(max_length=500, blank=True, default='')
    metadata = models.JSONField(default=dict, blank=True)
    class Meta:
        ordering = ['-created_at']
        indexes = [models.Index(fields=['user', 'is_read'])]

class NotificationTemplate(TenantAwareModel):
    name = models.CharField(max_length=255)
    code = models.SlugField(max_length=100, unique=True)
    subject = models.CharField(max_length=255)
    body = models.TextField(help_text="Use {{variables}} syntax")
    channels = models.JSONField(default=list)
    is_active = models.BooleanField(default=True)
    
class NotificationRule(TenantAwareModel):
    name = models.CharField(max_length=255)
    event_type = models.CharField(max_length=100)
    channels = models.JSONField(default=list)
    conditions = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)
''')
write('apps/notifications/views.py', '''from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Notification, NotificationTemplate
from apps.core.permissions import IsTenantAdmin

class NotificationViewSet(viewsets.ModelViewSet):
    filter_backends = [filters.SearchFilter]
    search_fields = ['title', 'message']
    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)
    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True, read_at=__import__('django').utils.timezone.now())
        return Response({'status': 'all marked read'})
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        notif = self.get_object()
        notif.is_read = True
        notif.read_at = __import__('django').utils.timezone.now()
        notif.save()
        return Response({'status': 'read'})

class NotificationTemplateViewSet(viewsets.ModelViewSet):
    queryset = NotificationTemplate.objects.all()
    permission_classes = [IsTenantAdmin]
    def get_queryset(self):
        return NotificationTemplate.objects.filter(tenant=self.request.tenant) if self.request.tenant else NotificationTemplate.objects.none()
    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)
''')
write('apps/notifications/urls.py', '''from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import NotificationViewSet, NotificationTemplateViewSet
router = DefaultRouter()
router.register(r'notifications', NotificationViewSet, basename='notification')
router.register(r'templates', NotificationTemplateViewSet, basename='notification-template')
urlpatterns = [path('', include(router.urls))]
''')

# Support App
write('apps/support/__init__.py', '')
write('apps/support/models.py', '''from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel, BaseModel

class SupportTicket(TenantAwareModel):
    PRIORITIES = [('low', 'پایین'), ('medium', 'متوسط'), ('high', 'بالا'), ('critical', 'بحرانی')]
    STATUSES = [('open', 'باز'), ('in_progress', 'در حال بررسی'), ('waiting', 'منتظر پاسخ'), ('resolved', 'حل شده'), ('closed', 'بسته شده')]
    title = models.CharField(max_length=255)
    description = models.TextField()
    priority = models.CharField(max_length=10, choices=PRIORITIES, default='medium')
    status = models.CharField(max_length=20, choices=STATUSES, default='open')
    created_by = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='tickets')
    assigned_to = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_tickets')
    category = models.CharField(max_length=100, blank=True, default='')
    class Meta:
        ordering = ['-created_at']

class TicketMessage(TenantAwareModel):
    ticket = models.ForeignKey(SupportTicket, on_delete=models.CASCADE, related_name='messages')
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE)
    message = models.TextField()
    attachments = models.JSONField(default=list, blank=True)
    class Meta:
        ordering = ['created_at']

class KnowledgeBaseArticle(TenantAwareModel):
    title = models.CharField(max_length=255)
    content = models.TextField()
    category = models.CharField(max_length=100, blank=True, default='')
    tags = models.JSONField(default=list, blank=True)
    is_published = models.BooleanField(default=False)
    views_count = models.PositiveIntegerField(default=0)
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    class Meta:
        ordering = ['-created_at']

class Announcement(TenantAwareModel):
    title = models.CharField(max_length=255)
    content = models.TextField()
    priority = models.CharField(max_length=10, default='medium')
    is_active = models.BooleanField(default=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    class Meta:
        ordering = ['-created_at']
''')
write('apps/support/views.py', '''from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import SupportTicket, TicketMessage, KnowledgeBaseArticle, Announcement
from apps.core.permissions import IsTenantAdmin

class TicketViewSet(viewsets.ModelViewSet):
    filter_backends = [filters.SearchFilter]
    search_fields = ['title', 'description']
    def get_queryset(self):
        return SupportTicket.objects.filter(tenant=self.request.tenant) if self.request.tenant else SupportTicket.objects.none()
    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)
    @action(detail=True, methods=['post'])
    def add_message(self, request, pk=None):
        ticket = self.get_object()
        msg = TicketMessage.objects.create(ticket=ticket, user=request.user, message=request.data.get('message', ''))
        return Response({'id': str(msg.id), 'message': msg.message, 'created_at': msg.created_at})

class ArticleViewSet(viewsets.ModelViewSet):
    queryset = KnowledgeBaseArticle.objects.filter(is_published=True)
    filter_backends = [filters.SearchFilter]
    search_fields = ['title', 'content', 'tags']
    @action(detail=True, methods=['post'])
    def view(self, request, pk=None):
        article = self.get_object()
        article.views_count += 1
        article.save(update_fields=['views_count'])
        return Response({'count': article.views_count})

class AnnouncementViewSet(viewsets.ModelViewSet):
    queryset = Announcement.objects.filter(is_active=True)
    filter_backends = [filters.SearchFilter]
    search_fields = ['title', 'content']
    permission_classes = [IsTenantAdmin]
    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)
''')
write('apps/support/urls.py', '''from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TicketViewSet, ArticleViewSet, AnnouncementViewSet
router = DefaultRouter()
router.register(r'tickets', TicketViewSet, basename='ticket')
router.register(r'articles', ArticleViewSet, basename='article')
router.register(r'announcements', AnnouncementViewSet, basename='announcement')
urlpatterns = [path('', include(router.urls))]
''')

# Scheduler App
write('apps/scheduler/__init__.py', '')
write('apps/scheduler/models.py', '''from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel

class ScheduledTask(TenantAwareModel):
    STATUSES = [('active', 'فعال'), ('paused', 'متوقف'), ('completed', 'تکمیل'), ('failed', 'خطا')]
    name = models.CharField(max_length=255)
    task_type = models.CharField(max_length=100)
    cron_expression = models.CharField(max_length=100, help_text="کوارتز کرون")
    timezone = models.CharField(max_length=64, default='Asia/Tehran')
    payload = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=20, choices=STATUSES, default='active')
    max_retries = models.PositiveIntegerField(default=3)
    retry_delay_seconds = models.PositiveIntegerField(default=300)
    timeout_seconds = models.PositiveIntegerField(default=3600)
    notify_on_failure = models.BooleanField(default=True)
    notify_on_success = models.BooleanField(default=False)
    last_run_at = models.DateTimeField(null=True, blank=True)
    last_run_status = models.CharField(max_length=20, blank=True, default='')
    next_run_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    class Meta:
        ordering = ['-created_at']

class TaskExecution(models.Model):
    task = models.ForeignKey(ScheduledTask, on_delete=models.CASCADE, related_name='executions')
    status = models.CharField(max_length=20)
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    duration_ms = models.PositiveIntegerField(null=True)
    result = models.JSONField(default=dict, blank=True)
    error_message = models.TextField(blank=True, default='')
    attempt = models.PositiveIntegerField(default=1)
    class Meta:
        ordering = ['-started_at']
''')
write('apps/scheduler/views.py', '''from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import ScheduledTask, TaskExecution
from apps.core.permissions import IsTenantAdmin

class ScheduledTaskViewSet(viewsets.ModelViewSet):
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'task_type']
    permission_classes = [IsTenantAdmin]
    def get_queryset(self):
        return ScheduledTask.objects.filter(tenant=self.request.tenant) if self.request.tenant else ScheduledTask.objects.none()
    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)
    @action(detail=True, methods=['post'])
    def pause(self, request, pk=None):
        task = self.get_object()
        task.status = 'paused'; task.save()
        return Response({'status': 'paused'})
    @action(detail=True, methods=['post'])
    def resume(self, request, pk=None):
        task = self.get_object()
        task.status = 'active'; task.save()
        return Response({'status': 'resumed'})
    @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        task = self.get_object()
        executions = TaskExecution.objects.filter(task=task)[:50]
        return Response([{
            'id': str(e.id), 'status': e.status, 'started_at': e.started_at,
            'duration_ms': e.duration_ms, 'error_message': e.error_message,
            'attempt': e.attempt
        } for e in executions])
''')
write('apps/scheduler/urls.py', '''from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ScheduledTaskViewSet
router = DefaultRouter()
router.register(r'scheduled-tasks', ScheduledTaskViewSet, basename='scheduled-task')
urlpatterns = [path('', include(router.urls))]
''')

# Backup App
write('apps/backup/__init__.py', '')
write('apps/backup/models.py', '''from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import TenantAwareModel, BaseModel

class BackupJob(TenantAwareModel):
    STATUSES = [('running', 'در حال اجرا'), ('completed', 'تکمیل'), ('failed', 'خطا'), ('pending', 'در انتظار')]
    TYPES = [('full', 'کامل'), ('incremental', 'افزایشی'), ('config', 'تنظیمات'), ('manual', 'دستی')]
    backup_type = models.CharField(max_length=20, choices=TYPES)
    status = models.CharField(max_length=20, choices=STATUSES, default='pending')
    file_size_bytes = models.BigIntegerField(null=True)
    file_path = models.CharField(max_length=500, blank=True, default='')
    encryption_enabled = models.BooleanField(default=True)
    retention_days = models.PositiveIntegerField(default=30)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True, default='')
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    class Meta:
        ordering = ['-created_at']

class BackupConfig(TenantAwareModel):
    auto_backup_enabled = models.BooleanField(default=True)
    backup_time = models.TimeField(default='03:00')
    retention_days = models.PositiveIntegerField(default=30)
    encryption_enabled = models.BooleanField(default=True)
    destination = models.CharField(max_length=50, default='local', choices=[('local', 'محلی'), ('s3', 'S3/Cloud')])
    s3_bucket = models.CharField(max_length=255, blank=True, default='')
    notify_on_failure = models.BooleanField(default=True)
    notify_email = models.EmailField(blank=True, default='')
    updated_at = models.DateTimeField(auto_now=True)
''')
write('apps/backup/views.py', '''from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import BackupJob, BackupConfig
from apps.core.permissions import IsTenantAdmin

class BackupJobViewSet(viewsets.ModelViewSet):
    permission_classes = [IsTenantAdmin]
    def get_queryset(self):
        return BackupJob.objects.filter(tenant=self.request.tenant) if self.request.tenant else BackupJob.objects.none()
    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)
    @action(detail=True, methods=['post'])
    def restore(self, request, pk=None):
        job = self.get_object()
        # Would trigger actual restore
        return Response({'status': 'restore_initiated', 'backup_id': str(job.id)})

class BackupConfigViewSet(viewsets.ModelViewSet):
    serializer_class = type('BCS', (__import__('rest_framework').serializers.ModelSerializer,), 
        {'Meta': type('Meta', (), {'model': BackupConfig, 'fields': '__all__'})})
    permission_classes = [IsTenantAdmin]
    def get_queryset(self):
        return BackupConfig.objects.filter(tenant=self.request.tenant) if self.request.tenant else BackupConfig.objects.none()
    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)
''')
write('apps/backup/urls.py', '''from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BackupJobViewSet, BackupConfigViewSet
router = DefaultRouter()
router.register(r'backup-jobs', BackupJobViewSet, basename='backup-job')
router.register(r'backup-config', BackupConfigViewSet, basename='backup-config')
urlpatterns = [path('', include(router.urls))]
''')

# ============================================================
# Dashboard App
# ============================================================
DASHBOARD_VIEWS = '''from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.db.models import Count, Q
from django.db.models.functions import TruncDate

from apps.tenants.models import Tenant
from apps.accounts.models import User, TenantUser, LoginHistory, UserSession
from apps.audit.models import AuditLog, SecurityLog
from apps.errors.models import ErrorGroup
from apps.licensing.models import License
from apps.monitoring.models import HealthCheck


class SuperAdminDashboard(APIView):
    """Aggregated dashboard data for Super Admin."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        
        # Factories
        total_factories = Tenant.objects.all().count()
        active_factories = Tenant.objects.filter(status='active').count()
        suspended_factories = Tenant.objects.filter(status='suspended').count()
        expiring_soon = License.objects.filter(
            end_date__gte=now,
            end_date__lte=now + timezone.timedelta(days=14),
            status='active',
        ).count()
        
        # Users
        total_users = User.objects.filter(is_active=True).count()
        online_users = UserSession.objects.filter(
            is_active=True,
            last_activity__gte=now - timezone.timedelta(minutes=15)
        ).values('user').distinct().count()
        locked_users = User.objects.filter(is_locked=True).count()
        
        # Logins
        logins_today = LoginHistory.objects.filter(
            created_at__gte=today_start,
            result='success'
        ).count()
        failed_logins_today = LoginHistory.objects.filter(
            created_at__gte=today_start,
            result='failed'
        ).count()
        
        # Errors
        total_errors = ErrorGroup.objects.filter(
            status='unresolved'
        ).count()
        errors_today = ErrorGroup.objects.filter(
            first_seen__gte=today_start
        ).count()
        
        # Security
        security_alerts = SecurityLog.objects.filter(
            level__in=['warning', 'critical'],
            created_at__gte=today_start
        ).count()
        
        # Activity
        recent_activities = AuditLog.objects.select_related('user', 'tenant')[:10]
        
        # Health
        health_status = {}
        for check in HealthCheck.objects.filter(checked_at__gte=now - timezone.timedelta(minutes=5)):
            health_status[check.service] = {
                'status': check.status,
                'latency_ms': check.latency_ms,
            }
        
        # API Usage
        from apps.api_gateway.models import APIUsageLog
        api_calls_today = APIUsageLog.objects.filter(
            created_at__gte=today_start
        ).count()
        
        # Active plans
        plan_counts = {}
        for plan in License.objects.filter(status='active').values('plan__name').annotate(count=Count('id')):
            plan_counts[plan['plan__name']] = plan['count']
        
        return Response({
            'factories': {
                'total': total_factories,
                'active': active_factories,
                'suspended': suspended_factories,
                'expiring_soon': expiring_soon,
            },
            'users': {
                'total': total_users,
                'online': online_users,
                'locked': locked_users,
            },
            'auth': {
                'logins_24h': logins_today,
                'failed_24h': failed_logins_today,
            },
            'errors': {
                'total_unresolved': total_errors,
                'count_24h': errors_today,
            },
            'security': {
                'alerts_24h': security_alerts,
            },
            'api': {
                'calls_24h': api_calls_today,
            },
            'licenses': {
                'by_plan': plan_counts,
            },
            'health': health_status,
            'recent_activities': [
                {
                    'id': str(a.id),
                    'user': a.user.full_name if a.user else 'System',
                    'action': a.action,
                    'tenant': a.tenant.name if a.tenant else None,
                    'created_at': a.created_at,
                }
                for a in recent_activities
            ],
        })


class FactoryDashboard(APIView):
    """Factory-specific dashboard."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        tenant = request.tenant
        if not tenant:
            return Response({'error': 'No tenant context'})
        
        now = timezone.now()
        
        users = TenantUser.objects.filter(tenant=tenant)
        total_users = users.count()
        active_users = users.filter(is_active=True).count()
        online = UserSession.objects.filter(
            tenant=tenant, is_active=True,
            last_activity__gte=now - timezone.timedelta(minutes=15)
        ).values('user').distinct().count()
        
        logs_24h = AuditLog.objects.filter(
            tenant=tenant,
            created_at__gte=now - timezone.timedelta(hours=24)
        ).count()
        
        errors_24h = ErrorGroup.objects.filter(
            tenant=tenant,
            first_seen__gte=now - timezone.timedelta(hours=24)
        ).count()
        
        license_obj = License.objects.filter(tenant=tenant, status='active').first()
        
        return Response({
            'users': {'total': total_users, 'active': active_users, 'online': online},
            'activity': {'logs_24h': logs_24h},
            'errors': {'count_24h': errors_24h},
            'license': {
                'status': license_obj.status if license_obj else 'no_license',
                'days_remaining': license_obj.days_remaining if license_obj else 0,
                'plan': license_obj.plan.name if license_obj and license_obj.plan else '-',
            },
            'storage': {
                'used_mb': 2048,  # Mock - would aggregate from actual storage
                'total_mb': 51200,
                'percent': 4,
            },
        })
'''

write('apps/dashboard/views.py', DASHBOARD_VIEWS)
write('apps/dashboard/__init__.py', '')
write('apps/dashboard/urls.py', '''from django.urls import path
from .views import SuperAdminDashboard, FactoryDashboard

urlpatterns = [
    path('dashboard/super-admin/', SuperAdminDashboard.as_view(), name='super-admin-dashboard'),
    path('dashboard/factory/', FactoryDashboard.as_view(), name='factory-dashboard'),
]
''')

# ============================================================
# Config: Root URL Configuration
# ============================================================
ROOT_URLS = '''"""
FactoryOS — Root URL Configuration
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # API Docs
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    
    # Apps
    path('api/', include('apps.accounts.urls')),
    path('api/', include('apps.tenants.urls')),
    path('api/', include('apps.roles.urls')),
    path('api/', include('apps.licensing.urls')),
    path('api/', include('apps.organization.urls')),
    path('api/', include('apps.security.urls')),
    path('api/', include('apps.audit.urls')),
    path('api/', include('apps.errors.urls')),
    path('api/', include('apps.api_gateway.urls')),
    path('api/', include('apps.connections.urls')),
    path('api/', include('apps.monitoring.urls')),
    path('api/', include('apps.notifications.urls')),
    path('api/', include('apps.support.urls')),
    path('api/', include('apps.scheduler.urls')),
    path('api/', include('apps.backup.urls')),
    path('api/', include('apps.dashboard.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
'''

write('config/urls.py', ROOT_URLS)

# ============================================================
# Config: WSGI + ASGI + Celery
# ============================================================
write('config/wsgi.py', '''import os
from django.core.wsgi import get_wsgi_application
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.production')
application = get_wsgi_application()
''')

write('config/asgi.py', '''import os
from django.core.asgi import get_asgi_application
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.production')
application = get_asgi_application()
''')

write('config/celery.py', '''import os
from celery import Celery
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.production')
app = Celery('factoryos')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
''')

write('config/__init__.py', 'from .celery import app as celery_app\n')

# ============================================================
# Scripts & Config Files
# ============================================================
write('.env.example', '''SECRET_KEY=your-secret-key-here
DEBUG=True
DB_NAME=factoryos
DB_USER=factoryos
DB_PASSWORD=factoryos
DB_HOST=localhost
DB_PORT=5432
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
CSRF_TRUSTED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
EMAIL_HOST=smtp.example.com
EMAIL_PORT=587
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=
DEFAULT_FROM_EMAIL=noreply@factoryos.com
REDIS_URL=redis://localhost:6379/1
''')

write('scripts/seed.py', '''#!/usr/bin/env python
"""
Seed the database with default data:
- Super admin user
- Permissions
- Default roles
- Sample plans
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.dev')

import django
django.setup()

from django.contrib.auth import get_user_model
from apps.roles.views import PermissionSeeder
from apps.roles.models import Role, Permission, RolePermission
from apps.licensing.models import Plan, FeatureFlag
from apps.tenants.models import Tenant

User = get_user_model()

def seed():
    # 1. Create super admin
    if not User.objects.filter(email='admin@factoryos.com').exists():
        admin = User.objects.create_superuser(
            email='admin@factoryos.com',
            full_name='مدیر سیستم',
            password='Admin@123456',
        )
        print(f'✓ Super admin created: admin@factoryos.com / Admin@123456')
    else:
        print('→ Super admin already exists')

    # 2. Seed permissions
    count = PermissionSeeder.seed()
    print(f'✓ {count} permissions seeded')

    # 3. Create default roles
    from apps.core.middlewares.tenant import _thread_locals
    from django.utils import timezone
    
    # Create a "system" tenant for global roles
    system_tenant, _ = Tenant.objects.get_or_create(
        code='SYSTEM',
        defaults={
            'name': 'سیستم',
            'slug': 'system',
            'status': Tenant.Status.ACTIVE,
        }
    )
    
    # Create default roles
    roles_data = [
        {'name': 'مدیر کل', 'code': 'super_admin', 'priority': 1, 'is_system': True},
        {'name': 'مدیر کارخانه', 'code': 'factory_owner', 'priority': 2, 'is_system': True},
        {'name': 'مدیر سیستم کارخانه', 'code': 'factory_admin', 'priority': 3, 'is_system': True},
        {'name': 'ناظر', 'code': 'supervisor', 'priority': 4, 'is_system': True},
        {'name': 'اپراتور', 'code': 'operator', 'priority': 5, 'is_system': True},
        {'name': 'کارمند', 'code': 'employee', 'priority': 6, 'is_system': True},
        {'name': 'مهمان', 'code': 'guest', 'priority': 7, 'is_system': True},
    ]
    
    for rd in roles_data:
        role, created = Role.objects.get_or_create(
            tenant=system_tenant,
            code=rd['code'],
            defaults={**rd, 'tenant': system_tenant},
        )
        if created:
            print(f'✓ Role created: {role.name}')
    
    # 4. Seed plans
    plans_data = [
        {
            'name': 'رایگان', 'code': 'free', 'sort_order': 1, 'is_public': True,
            'max_users': 10, 'max_admins': 1, 'max_storage_mb': 512, 'max_api_calls_per_day': 1000,
            'features': {
                'custom_domain': False, 'sso': False, 'audit_logs': True,
                'export_csv': True, 'export_pdf': False, 'api_access': True,
                'webhooks': False, 'ai_module': False, 'plc_interface': False,
                'form_builder': False, 'bi_reports': False, 'mqtt_broker': False,
            }
        },
        {
            'name': 'نقره‌ای', 'code': 'silver', 'sort_order': 2, 'is_public': True,
            'max_users': 50, 'max_admins': 5, 'max_storage_mb': 10240, 'max_api_calls_per_day': 50000,
            'annual_price': 12000000,
            'features': {
                'custom_domain': True, 'sso': False, 'audit_logs': True,
                'export_csv': True, 'export_pdf': True, 'api_access': True,
                'webhooks': True, 'ai_module': False, 'plc_interface': False,
                'form_builder': False, 'bi_reports': False, 'mqtt_broker': False,
            }
        },
        {
            'name': 'طلایی', 'code': 'gold', 'sort_order': 3, 'is_public': True,
            'max_users': 200, 'max_admins': 20, 'max_storage_mb': 51200, 'max_api_calls_per_day': 200000,
            'annual_price': 36000000,
            'features': {
                'custom_domain': True, 'sso': True, 'audit_logs': True,
                'export_csv': True, 'export_pdf': True, 'api_access': True,
                'webhooks': True, 'ai_module': False, 'plc_interface': True,
                'form_builder': True, 'bi_reports': True, 'mqtt_broker': True,
            }
        },
        {
            'name': 'سازمانی', 'code': 'enterprise', 'sort_order': 4, 'is_public': False,
            'max_users': 99999, 'max_admins': 9999, 'max_storage_mb': 999999, 'max_api_calls_per_day': 9999999,
            'features': {
                'custom_domain': True, 'sso': True, 'audit_logs': True,
                'export_csv': True, 'export_pdf': True, 'api_access': True,
                'webhooks': True, 'ai_module': True, 'plc_interface': True,
                'form_builder': True, 'bi_reports': True, 'mqtt_broker': True,
            }
        },
    ]
    
    for pd in plans_data:
        features = pd.pop('features')
        plan, created = Plan.objects.get_or_create(
            code=pd['code'],
            defaults={**pd, 'features': features},
        )
        if created:
            print(f'✓ Plan created: {plan.name}')

    # 5. Seed feature flags
    features_data = [
        ('ai_predictive_maintenance', 'نگهداری پیش‌بینی', 'ai', 'ai_module'),
        ('plc_dashboard', 'داشبورد PLC', 'plc', 'plc_interface'),
        ('form_builder', 'فرم‌ساز', 'tools', 'form_builder'),
        ('bi_reports', 'گزارشات BI', 'analytics', 'bi_reports'),
        ('mqtt_broker', 'MQTT Broker', 'iot', 'mqtt_broker'),
        ('custom_domain', 'دامنه اختصاصی', 'branding', 'settings'),
        ('sso', 'ورود یکپارچه (SSO)', 'security', 'settings'),
        ('audit_logs', 'لاگ حسابرسی', 'security', 'audit'),
        ('webhooks', 'وب‌هوک', 'integration', 'connections'),
        ('data_export', 'خروجی داده', 'tools', 'data'),
        ('two_factor_auth', 'احراز هویت دو مرحله‌ای', 'security', 'accounts'),
        ('api_access', 'دسترسی API', 'integration', 'api_gateway'),
    ]
    
    for code, name, category, module in features_data:
        ff, created = FeatureFlag.objects.get_or_create(
            code=code,
            defaults={
                'name': name,
                'category': category,
                'module': module,
                'default_status': 'active' if code in ['audit_logs', 'two_factor_auth', 'api_access'] else 'disabled',
            }
        )
        if created:
            print(f'✓ Feature flag created: {ff.name}')

    print('\\n✅ Seeding complete!')
    print('   Admin login: admin@factoryos.com / Admin@123456')

if __name__ == '__main__':
    seed()
''')

write('scripts/deploy.sh', '''#!/bin/bash
# FactoryOS Deployment Script
set -e

echo "=== FactoryOS Deployment ==="

# 1. Build frontend
echo "Building frontend..."
cd frontend && npm ci && npm run build && cd ..

# 2. Install backend deps
echo "Installing Python deps..."
pip install -r requirements/production.txt

# 3. Migrate
echo "Running migrations..."
python manage.py migrate --settings=config.settings.production

# 4. Seed
echo "Seeding data..."
python scripts/seed.py

# 5. Collect static
echo "Collecting static..."
python manage.py collectstatic --noinput

# 6. Restart services
echo "Restarting services..."
systemctl restart factoryos-web
systemctl restart factoryos-worker
systemctl restart factoryos-beat

echo "=== Deployment complete! ==="
''')

write('docker-compose.yml', '''version: "3.9"
services:
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: factoryos
      POSTGRES_USER: factoryos
      POSTGRES_PASSWORD: factoryos
    volumes:
      - pgdata:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U factoryos"]
      interval: 10s

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s

  api:
    build:
      context: .
      dockerfile: Dockerfile
    environment:
      SECRET_KEY: change-me-in-production
      DB_HOST: db
      REDIS_URL: redis://redis:6379/1
      CORS_ALLOWED_ORIGINS: http://localhost:3000
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_healthy
    ports:
      - "8000:8000"
    volumes:
      - staticfiles:/app/staticfiles
      - mediafiles:/app/media
    command: gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 4

  worker:
    build: .
    environment:
      SECRET_KEY: change-me-in-production
      DB_HOST: db
      REDIS_URL: redis://redis:6379/1
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_healthy
    command: celery -A config worker -l info

  beat:
    build: .
    environment:
      SECRET_KEY: change-me-in-production
      DB_HOST: db
      REDIS_URL: redis://redis:6379/1
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_healthy
    command: celery -A config beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/conf.d/default.conf:ro
      - staticfiles:/static:ro
      - mediafiles:/media:ro
    depends_on:
      - api

volumes:
  pgdata:
  staticfiles:
  mediafiles:
''')

write('Dockerfile', '''FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends gcc libpq-dev && rm -rf /var/lib/apt/lists/*
COPY requirements/ requirements/
RUN pip install --no-cache-dir -r requirements/production.txt
COPY . .
RUN python manage.py collectstatic --noinput --settings=config.settings.production
EXPOSE 8000
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "4"]
''')

write('nginx.conf', '''server {
    listen 80;
    server_name _;
    client_max_body_size 100M;

    location /static/ {
        alias /app/staticfiles/;
        expires 30d;
    }

    location /media/ {
        alias /app/media/;
    }

    location /api/ {
        proxy_pass http://api:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /admin/ {
        proxy_pass http://api:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location / {
        proxy_pass http://frontend:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
''')

write('Makefile', '''.PHONY: help dev migrate seed test build deploy

help:
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\\033[36m%-20s\\033[0m %s\\n", $$1, $$2}'

dev:  ## Run development server
	python manage.py runserver 0.0.0.0:8000 --settings=config.settings.dev

migrate:  ## Run database migrations
	python manage.py makemigrations
	python manage.py migrate --settings=config.settings.dev

seed:  ## Seed database with default data
	python scripts/seed.py

test:  ## Run tests
	pytest --cov=apps --cov-report=term-missing

build:  ## Build Docker images
	docker-compose build

deploy:  ## Deploy with Docker Compose
	docker-compose up -d
''')

write('pyproject.toml', '''[tool.black]
line-length = 100
target-version = ["py310"]

[tool.isort]
profile = "black"
line_length = 100

[tool.pytest.ini_options]
DJANGO_SETTINGS_MODULE = "config.settings.dev"
python_files = ["tests.py", "test_*.py"]
test_paths = ["apps"]

[tool.coverage.run]
source = ["apps"]
''')

write('requirements/dev.txt', '-r base.txt\npytest-watch\ndjango-extensions\nipython\n')
write('requirements/production.txt', '-r base.txt\ngunicorn\ndjango-celery-beat\n')

print("\\n✅ ALL FILES GENERATED SUCCESSFULLY!")
print("=" * 50)
print("Next steps:")
print("1. cd factoryos_v2")
print("2. python -m venv venv")
print("3. pip install -r requirements/dev.txt")
print("4. python manage.py migrate --settings=config.settings.dev")
print("5. python scripts/seed.py")
print("6. python manage.py runserver")
