
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("dashboards", views.DashboardViewSet, basename="dashboards")
router.register("widgets", views.WidgetViewSet, basename="widgets")
urlpatterns = router.urls
