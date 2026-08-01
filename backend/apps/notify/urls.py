from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("notification-templates", views.NotificationTemplateViewSet, basename="notification-templates")
router.register("notification-channels", views.NotificationChannelViewSet, basename="notification-channels")
router.register("notification-dispatches", views.NotificationDispatchViewSet, basename="notification-dispatches")
router.register("notification-rules", views.NotificationRuleViewSet, basename="notification-rules")
router.register("subscribers", views.SubscriberViewSet, basename="subscribers")

urlpatterns = router.urls
