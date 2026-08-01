
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("companies", views.CompanyViewSet, basename="companies")
router.register("factory-sites", views.FactorySiteViewSet, basename="factory-sites")
router.register("buildings", views.BuildingViewSet, basename="buildings")
router.register("floors", views.FloorViewSet, basename="floors")
router.register("departments", views.DepartmentViewSet, basename="departments")
router.register("sections", views.SectionViewSet, basename="sections")
router.register("production-halls", views.ProductionHallViewSet, basename="production-halls")

urlpatterns = router.urls + [
    path("org-tree/", views.OrgTreeViewSet.as_view({"get": "list"}), name="org-tree"),
]
