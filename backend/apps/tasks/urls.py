
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("task-definitions", views.TaskDefinitionViewSet, basename="task-definitions")
router.register("task-assignments", views.TaskAssignmentViewSet, basename="task-assignments")
urlpatterns = router.urls
