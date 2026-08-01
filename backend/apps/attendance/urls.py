
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("attendance-logs", views.AttendanceLogViewSet, basename="attendance-logs")
router.register("attendance-summary", views.AttendanceSummaryViewSet, basename="attendance-summary")
urlpatterns = router.urls
