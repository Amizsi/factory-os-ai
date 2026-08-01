from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("alarm-rules", views.AlarmRuleViewSet, basename="alarm-rules")
router.register("alarm-events", views.AlarmEventViewSet, basename="alarm-events")
router.register("alarm-escalations", views.AlarmEscalationViewSet, basename="alarm-escalations")
router.register("alarm-shelves", views.AlarmShelveViewSet, basename="alarm-shelves")
router.register("lock-screens", views.LockScreenSessionViewSet, basename="lock-screens")

urlpatterns = router.urls
