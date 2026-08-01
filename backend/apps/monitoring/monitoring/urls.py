
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"live-monitors", views.LiveMonitorViewSet)
router.register(r"heartbeats", views.HeartbeatViewSet)
router.register(r"performance-metrics", views.PerformanceMetricViewSet)
router.register(r"monitoring", views.MonitoringViewSet, basename="monitoring")
urlpatterns = router.urls
