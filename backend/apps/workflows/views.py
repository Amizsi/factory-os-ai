from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count
from django.utils import timezone
from .models import WorkflowDefinition, WorkflowStep, WorkflowInstance, WorkflowApproval, WorkflowAssignment
from .serializers import (
    WorkflowDefinitionSerializer, WorkflowDefinitionListSerializer,
    WorkflowStepSerializer, WorkflowInstanceSerializer, WorkflowInstanceDetailSerializer,
    WorkflowApprovalSerializer, WorkflowAssignmentSerializer,
)


class WorkflowDefinitionViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filterset_fields = ["status", "trigger_type"]
    search_fields = ["name", "code", "description"]

    def get_serializer_class(self):
        if self.action == "list":
            return WorkflowDefinitionListSerializer
        return WorkflowDefinitionSerializer

    def get_queryset(self):
        return WorkflowDefinition.objects.filter(tenant=self.request.tenant).annotate(
            instance_count=Count("instances")
        )

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    def perform_update(self, serializer):
        serializer.save(updated_by=self.request.user)

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        wf = self.get_object()
        wf.status = "active"
        wf.save()
        return Response({"status": "active"})

    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        wf = self.get_object()
        wf.status = "inactive"
        wf.save()
        return Response({"status": "inactive"})


class WorkflowStepViewSet(viewsets.ModelViewSet):
    serializer_class = WorkflowStepSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return WorkflowStep.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class WorkflowInstanceViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filterset_fields = ["workflow", "status", "assigned_to"]
    search_fields = ["title", "description"]

    def get_serializer_class(self):
        if self.action in ("retrieve", "detail"):
            return WorkflowInstanceDetailSerializer
        return WorkflowInstanceSerializer

    def get_queryset(self):
        return WorkflowInstance.objects.filter(tenant=self.request.tenant).select_related("workflow")

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user,
                       started_at=timezone.now(), status="active")

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        instance = self.get_object()
        if instance.status != "active":
            return Response({"error": "فقط نمونه‌های فعال قابل تأیید هستند"}, status=400)
        comment = request.data.get("comment", "")
        step_id = request.data.get("step_id", instance.current_step)
        approval = WorkflowApproval.objects.create(
            tenant=request.tenant, instance=instance,
            step_id=step_id, step_name=step_id,
            decision="approved", comment=comment, user=request.user,
        )
        instance.status = "completed"
        instance.completed_at = timezone.now()
        instance.save()
        return Response(WorkflowInstanceDetailSerializer(instance).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        instance = self.get_object()
        if instance.status != "active":
            return Response({"error": "فقط نمونه‌های فعال قابل رد هستند"}, status=400)
        comment = request.data.get("comment", "")
        step_id = request.data.get("step_id", instance.current_step)
        WorkflowApproval.objects.create(
            tenant=request.tenant, instance=instance,
            step_id=step_id, step_name=step_id,
            decision="rejected", comment=comment, user=request.user,
        )
        instance.status = "rejected"
        instance.completed_at = timezone.now()
        instance.save()
        return Response(WorkflowInstanceDetailSerializer(instance).data)

    @action(detail=True, methods=["post"])
    def delegate(self, request, pk=None):
        instance = self.get_object()
        to_user_id = request.data.get("to_user_id")
        if not to_user_id:
            return Response({"error": "to_user_id required"}, status=400)
        comment = request.data.get("comment", "")
        step_id = request.data.get("step_id", instance.current_step)
        WorkflowApproval.objects.create(
            tenant=request.tenant, instance=instance,
            step_id=step_id, step_name=step_id,
            decision="delegated", comment=comment, user=request.user,
            delegated_to_id=to_user_id,
        )
        instance.assigned_to_id = to_user_id
        instance.save()
        return Response(WorkflowInstanceDetailSerializer(instance).data)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        instance = self.get_object()
        instance.status = "cancelled"
        instance.completed_at = timezone.now()
        instance.save()
        return Response({"status": "cancelled"})

    @action(detail=False, methods=["get"])
    def my_tasks(self, request):
        qs = self.get_queryset().filter(assigned_to=request.user, status="active")
        return Response(WorkflowInstanceSerializer(qs, many=True).data)

    @action(detail=False, methods=["get"])
    def dashboard(self, request):
        tenant = request.tenant
        qs = WorkflowInstance.objects.filter(tenant=tenant)
        return Response({
            "total": qs.count(),
            "active": qs.filter(status="active").count(),
            "completed": qs.filter(status="completed").count(),
            "rejected": qs.filter(status="rejected").count(),
            "my_active": qs.filter(assigned_to=request.user, status="active").count(),
            "by_status": qs.values("status").annotate(count=Count("id")),
            "by_workflow": qs.values("workflow__name").annotate(count=Count("id")),
        })


class WorkflowApprovalViewSet(viewsets.ModelViewSet):
    serializer_class = WorkflowApprovalSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return WorkflowApproval.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class WorkflowAssignmentViewSet(viewsets.ModelViewSet):
    serializer_class = WorkflowAssignmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return WorkflowAssignment.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)
