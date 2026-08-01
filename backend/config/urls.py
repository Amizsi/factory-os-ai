"""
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
    
    # Phase 1 — Core (16 apps)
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
    path('api/', include('apps.notifications.urls')),
    path('api/', include('apps.support.urls')),
    path('api/', include('apps.scheduler.urls')),
    path('api/', include('apps.backup.urls')),
    path('api/', include('apps.monitoring.urls')),
    path('api/', include('apps.dashboard.urls')),

    # Phase 2 — Industrial Data Platform (8 apps)
    path('api/', include('apps.plcs.urls')),
    path('api/', include('apps.forms.urls')),
    path('api/', include('apps.warehouse.urls')),
    path('api/', include('apps.analysis.urls')),
    path('api/', include('apps.charts.urls')),
    path('api/', include('apps.formulas.urls')),
    path('api/', include('apps.dashboards.urls')),
    path('api/', include('apps.reports.urls')),

    # Phase 3 — Alarms & Incidents (5 apps)
    path('api/', include('apps.alarms.urls')),
    path('api/', include('apps.incidents.urls')),
    path('api/', include('apps.workflows.urls')),
    path('api/', include('apps.notify.urls')),
    path('api/', include('apps.capa.urls')),

    # Phase 4 — Manufacturing Execution (MES, 8 apps)
    path('api/', include('apps.factory.urls')),
    path('api/', include('apps.personnel.urls')),
    path('api/', include('apps.shift.urls')),
    path('api/', include('apps.production.urls')),
    path('api/', include('apps.manufacturing.urls')),
    path('api/', include('apps.kpi_engine.urls')),
    path('api/', include('apps.attendance.urls')),
    path('api/', include('apps.tasks.urls')),
    path('api/', include('apps.rules.urls')),

    # Phase 5 — AI Analytics (namespaced under /api/ai/)
    path('api/ai/', include('apps.ai_providers.urls')),
    path('api/ai/', include('apps.ai_analytics.urls')),
    path('api/ai/', include('apps.ai_copilot.urls')),
    path('api/ai/', include('apps.ai_predictions.urls')),
    path('api/ai/', include('apps.ai_rca.urls')),
    path('api/ai/', include('apps.export_center.urls')),
    path('api/ai/', include('apps.report_engine.urls')),
    path('api/ai/', include('apps.share_center.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
