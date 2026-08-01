
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("products", views.ProductViewSet, basename="products")
router.register("product-categories", views.ProductCategoryViewSet, basename="product-categories")
router.register("recipes", views.RecipeViewSet, basename="recipes")
router.register("boms", views.BOMViewSet, basename="boms")
router.register("materials", views.MaterialViewSet, basename="materials")
router.register("material-batches", views.MaterialBatchViewSet, basename="material-batches")
router.register("work-orders", views.WorkOrderViewSet, basename="work-orders")
router.register("production-records", views.ProductionRecordViewSet, basename="production-records")
router.register("production-downtime", views.ProductionDowntimeViewSet, basename="production-downtime")
router.register("quality-checks", views.QualityCheckViewSet, basename="quality-checks")
urlpatterns = router.urls
