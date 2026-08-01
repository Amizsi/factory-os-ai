from rest_framework.views import APIView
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
