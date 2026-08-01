from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("capa-requests", views.CAPARequestViewSet, basename="capa-requests")
router.register("capa-actions", views.CAPAActionViewSet, basename="capa-actions")
router.register("capa-attachments", views.CAPAAttachmentViewSet, basename="capa-attachments")
router.register("capa-timeline", views.CAPATimelineViewSet, basename="capa-timeline")

urlpatterns = router.urls
