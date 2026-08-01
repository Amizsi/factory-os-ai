from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("prediction-models", views.PredictionModelViewSet, basename="prediction-models")
router.register("prediction-results", views.PredictionResultViewSet, basename="prediction-results")
urlpatterns = router.urls
