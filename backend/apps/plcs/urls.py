
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"plcs", views.PLCViewSet, basename="plc")
router.register(r"tags", views.TagViewSet, basename="tag")
router.register(r"tag-groups", views.TagGroupViewSet, basename="taggroup")
router.register(r"alarms", views.AlarmViewSet, basename="alarm")
router.register(r"discovery-logs", views.DiscoveryLogViewSet, basename="discoverylog")

urlpatterns = router.urls
