from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("chat-sessions", views.ChatSessionViewSet, basename="chat-sessions")
router.register("chat-messages", views.ChatMessageViewSet, basename="chat-messages")
urlpatterns = router.urls
