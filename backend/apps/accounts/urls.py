from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AuthViewSet, UserViewSet, TenantUserViewSet

router = DefaultRouter()
router.register(r'auth', AuthViewSet, basename='auth')
router.register(r'users', UserViewSet, basename='user')

urlpatterns = [
    path('', include(router.urls)),
    path('tenants/<uuid:tenant_pk>/users/',
         TenantUserViewSet.as_view({'get': 'list', 'post': 'create'}),
         name='tenant-users'),
]
