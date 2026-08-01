from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("export-jobs", views.ExportJobViewSet, basename="export-jobs")
router.register("export-templates", views.ExportTemplateViewSet, basename="export-templates")
urlpatterns = router.urls
