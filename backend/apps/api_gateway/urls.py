from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import APIKeyViewSet, OAuthClientViewSet

router = DefaultRouter()
router.register(r'api-keys', APIKeyViewSet, basename='api-key')
router.register(r'oauth-clients', OAuthClientViewSet, basename='oauth-client')

urlpatterns = [
    path('', include(router.urls)),
]
