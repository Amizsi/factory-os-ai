
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("kpi-definitions", views.KPIDefinitionViewSet, basename="kpi-definitions")
router.register("kpi-instances", views.KPIInstanceViewSet, basename="kpi-instances")
router.register("kpi-targets", views.KPITargetViewSet, basename="kpi-targets")
urlpatterns = router.urls
