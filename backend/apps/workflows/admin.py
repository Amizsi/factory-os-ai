from django.contrib import admin
from .models import WorkflowDefinition, WorkflowStep, WorkflowInstance, WorkflowApproval, WorkflowAssignment


@admin.register(WorkflowDefinition)
class WorkflowDefinitionAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "version", "status", "trigger_type", "timeout_hours"]
    list_filter = ["status", "trigger_type"]


@admin.register(WorkflowStep)
class WorkflowStepAdmin(admin.ModelAdmin):
    list_display = ["workflow", "name", "step_type", "assignee_type", "sort_order"]


@admin.register(WorkflowInstance)
class WorkflowInstanceAdmin(admin.ModelAdmin):
    list_display = ["title", "workflow", "status", "assigned_to", "created_at"]
    list_filter = ["status"]


@admin.register(WorkflowApproval)
class WorkflowApprovalAdmin(admin.ModelAdmin):
    list_display = ["instance", "step_name", "decision", "user", "created_at"]


@admin.register(WorkflowAssignment)
class WorkflowAssignmentAdmin(admin.ModelAdmin):
    list_display = ["instance", "step_id", "user", "status"]
