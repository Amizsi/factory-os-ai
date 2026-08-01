from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TicketViewSet, ArticleViewSet, AnnouncementViewSet
router = DefaultRouter()
router.register(r'tickets', TicketViewSet, basename='ticket')
router.register(r'articles', ArticleViewSet, basename='article')
router.register(r'announcements', AnnouncementViewSet, basename='announcement')
urlpatterns = [path('', include(router.urls))]
