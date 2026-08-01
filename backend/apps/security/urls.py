from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SecurityPolicyViewSet, IPWhitelistViewSet, IPBlacklistViewSet

router = DefaultRouter()
router.register(r'security-policy', SecurityPolicyViewSet, basename='security-policy')
router.register(r'ip-whitelist', IPWhitelistViewSet, basename='ip-whitelist')
router.register(r'ip-blacklist', IPBlacklistViewSet, basename='ip-blacklist')

urlpatterns = [
    path('', include(router.urls)),
]
