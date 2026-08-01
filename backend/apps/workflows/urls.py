from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("workflows", views.WorkflowDefinitionViewSet, basename="workflows")
router.register("workflow-steps", views.WorkflowStepViewSet, basename="workflow-steps")
router.register("workflow-instances", views.WorkflowInstanceViewSet, basename="workflow-instances")
router.register("workflow-approvals", views.WorkflowApprovalViewSet, basename="workflow-approvals")
router.register("workflow-assignments", views.WorkflowAssignmentViewSet, basename="workflow-assignments")

urlpatterns = router.urls
