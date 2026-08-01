from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"providers", views.ProviderViewSet, basename="providers")
urlpatterns = router.urls
