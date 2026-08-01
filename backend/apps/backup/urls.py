from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BackupJobViewSet, BackupConfigViewSet
router = DefaultRouter()
router.register(r'backup-jobs', BackupJobViewSet, basename='backup-job')
router.register(r'backup-config', BackupConfigViewSet, basename='backup-config')
urlpatterns = [path('', include(router.urls))]
