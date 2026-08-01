
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("production-lines", views.ProductionLineViewSet, basename="production-lines")
router.register("work-cells", views.WorkCellViewSet, basename="work-cells")
router.register("machine-groups", views.MachineGroupViewSet, basename="machine-groups")
router.register("machines", views.MachineViewSet, basename="machines")
router.register("machine-sensors", views.MachineSensorViewSet, basename="machine-sensors")
router.register("machine-documents", views.MachineDocumentViewSet, basename="machine-documents")
urlpatterns = router.urls
