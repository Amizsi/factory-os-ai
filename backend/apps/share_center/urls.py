from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("share-links", views.ShareLinkViewSet, basename="share-links")
urlpatterns = router.urls
