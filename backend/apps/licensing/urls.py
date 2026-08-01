from django.urls import path, include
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
