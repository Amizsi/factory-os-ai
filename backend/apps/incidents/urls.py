from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("incidents", views.IncidentViewSet, basename="incidents")
router.register("incident-timeline", views.IncidentTimelineViewSet, basename="incident-timeline")
router.register("incident-attachments", views.IncidentAttachmentViewSet, basename="incident-attachments")
router.register("slas", views.SLAViewSet, basename="slas")

urlpatterns = router.urls
