
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("employees", views.EmployeeViewSet, basename="employees")
router.register("employee-skills", views.EmployeeSkillViewSet, basename="employee-skills")
router.register("employee-education", views.EmployeeEducationViewSet, basename="employee-education")
urlpatterns = router.urls
