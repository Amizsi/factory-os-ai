from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ConnectionViewSet, WebhookViewSet
router = DefaultRouter()
router.register(r'connections', ConnectionViewSet, basename='connection')
router.register(r'webhooks', WebhookViewSet, basename='webhook')
urlpatterns = [path('', include(router.urls))]
