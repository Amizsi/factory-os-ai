from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("report-templates", views.ReportTemplateViewSet, basename="report-templates")
router.register("report-schedules", views.ReportScheduleViewSet, basename="report-schedules")
urlpatterns = router.urls
