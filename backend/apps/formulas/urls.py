
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("formulas", views.FormulaViewSet, basename="formulas")
router.register("formula-functions", views.FormulaFunctionViewSet, basename="formula-functions")
urlpatterns = router.urls
