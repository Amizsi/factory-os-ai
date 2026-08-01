from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AuditLogViewSet, ActivityLogViewSet, SecurityLogViewSet

router = DefaultRouter()
router.register(r'audit-logs', AuditLogViewSet, basename='audit-log')
router.register(r'activity-logs', ActivityLogViewSet, basename='activity-log')
router.register(r'security-logs', SecurityLogViewSet, basename='security-log')

urlpatterns = [
    path('', include(router.urls)),
]
