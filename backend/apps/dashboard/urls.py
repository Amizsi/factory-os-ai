from django.urls import path
from .views import SuperAdminDashboard, FactoryDashboard

urlpatterns = [
    path('dashboard/super-admin/', SuperAdminDashboard.as_view(), name='super-admin-dashboard'),
    path('dashboard/factory/', FactoryDashboard.as_view(), name='factory-dashboard'),
]
