#!/usr/bin/env python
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

    print('\n✅ Seeding complete!')
    print('   Admin login: admin@factoryos.com / Admin@123456')

if __name__ == '__main__':
    seed()
