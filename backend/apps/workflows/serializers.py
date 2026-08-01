from rest_framework import serializers
from .models import WorkflowDefinition, WorkflowStep, WorkflowInstance, WorkflowApproval, WorkflowAssignment


class WorkflowStepSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkflowStep
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]


class WorkflowDefinitionSerializer(serializers.ModelSerializer):
    steps = WorkflowStepSerializer(many=True, read_only=True)
    instance_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = WorkflowDefinition
        fields = "__all__"
        read_only_fields = ["tenant", "version", "created_at", "updated_at"]


class WorkflowDefinitionListSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = WorkflowDefinition
        fields = ["id", "name", "code", "version", "status", "status_display",
                  "trigger_type", "timeout_hours", "created_at"]


class WorkflowInstanceSerializer(serializers.ModelSerializer):
    workflow_name = serializers.CharField(source="workflow.name", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = WorkflowInstance
        fields = "__all__"
        read_only_fields = ["tenant", "started_at", "completed_at", "timed_out_at",
                           "created_at", "updated_at"]


class WorkflowInstanceDetailSerializer(serializers.ModelSerializer):
    workflow_name = serializers.CharField(source="workflow.name", read_only=True)
    approvals = serializers.SerializerMethodField()

    class Meta:
        model = WorkflowInstance
        fields = "__all__"
        read_only_fields = ["tenant", "started_at", "completed_at", "timed_out_at",
                           "created_at", "updated_at"]

    def get_approvals(self, obj):
        return WorkflowApprovalSerializer(obj.approvals.all(), many=True).data


class WorkflowApprovalSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.get_full_name", read_only=True)

    class Meta:
        model = WorkflowApproval
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]


class WorkflowAssignmentSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.get_full_name", read_only=True)

    class Meta:
        model = WorkflowAssignment
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]
