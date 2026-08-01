
from rest_framework import serializers
from .models import TaskDefinition, TaskAssignment, TaskChecklist


class TaskDefinitionSerializer(serializers.ModelSerializer):
    class Meta: model = TaskDefinition; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class TaskChecklistSerializer(serializers.ModelSerializer):
    class Meta: model = TaskChecklist; fields = "__all__"; read_only_fields = ["tenant"]


class TaskAssignmentSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    task_name = serializers.CharField(source="task_definition.name", read_only=True)
    checklist = TaskChecklistSerializer(many=True, read_only=True)
    class Meta: model = TaskAssignment; fields = "__all__"; read_only_fields = ["tenant", "created_at"]
