from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ErrorGroupViewSet

router = DefaultRouter()
router.register(r'errors', ErrorGroupViewSet, basename='error-group')

urlpatterns = [
    path('', include(router.urls)),
]
