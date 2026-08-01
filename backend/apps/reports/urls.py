
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("reports", views.ReportViewSet, basename="reports")
router.register("report-templates", views.ReportTemplateViewSet, basename="report-templates")
urlpatterns = router.urls
