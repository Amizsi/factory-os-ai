from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import OrganizationalUnitViewSet, PositionViewSet

router = DefaultRouter()
router.register(r'organization', OrganizationalUnitViewSet, basename='org-unit')
router.register(r'positions', PositionViewSet, basename='position')

urlpatterns = [
    path('', include(router.urls)),
]
