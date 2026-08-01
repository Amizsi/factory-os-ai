from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import HealthCheckViewSet, MetricViewSet
router = DefaultRouter()
router.register(r'health', HealthCheckViewSet, basename='health')
router.register(r'metrics', MetricViewSet, basename='metric')
urlpatterns = [path('', include(router.urls))]
