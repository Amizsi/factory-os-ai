
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("charts", views.ChartViewSet, basename="charts")
urlpatterns = router.urls
