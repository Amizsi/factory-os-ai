import io
import qrcode
import pyotp
from django.conf import settings
from django.utils import timezone
from django.contrib.auth import authenticate
from rest_framework import filters, status, viewsets, generics, permissions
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
    queryset = User.objects.filter(is_active=True).order_by('-date_joined')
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
        qs = User.objects.all().order_by('-date_joined')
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
        return TenantUser.objects.filter(tenant_id=tenant_id).select_related('user', 'role').order_by('-joined_at')

    @action(detail=True, methods=['post'])
    def change_role(self, request, tenant_pk=None, pk=None):
        tu = self.get_object()
        role_id = request.data.get('role_id')
        from apps.roles.models import Role
        tu.role = Role.objects.get(id=role_id)
        tu.save()
        return Response({'status': 'role updated'})
