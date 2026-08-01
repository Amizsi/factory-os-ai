
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import TaskDefinition, TaskAssignment, TaskChecklist
from .serializers import TaskDefinitionSerializer, TaskAssignmentSerializer, TaskChecklistSerializer


class TaskDefinitionViewSet(viewsets.ModelViewSet):
    serializer_class = TaskDefinitionSerializer; permission_classes = [IsAuthenticated]
    def get_queryset(self): return TaskDefinition.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class TaskAssignmentViewSet(viewsets.ModelViewSet):
    serializer_class = TaskAssignmentSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["employee", "status", "priority", "task_definition", "work_order"]
    def get_queryset(self):
        return TaskAssignment.objects.filter(tenant=self.request.tenant).select_related("employee", "task_definition")

    def perform_create(self, s): s.save(tenant=self.request.tenant)

    @action(detail=True, methods=["post"])
    def start(self, request, pk=None):
        task = self.get_object(); task.status = "in_progress"; task.started_at = timezone.now(); task.save()
        return Response(TaskAssignmentSerializer(task).data)

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        task = self.get_object()
        data = request.data
        task.status = "completed"; task.completed_at = timezone.now()
        task.notes = data.get("notes", ""); task.save()
        if data.get("checklist"):
            for item in data["checklist"]:
                TaskChecklist.objects.create(tenant=request.tenant, assignment=task, **item)
        return Response(TaskAssignmentSerializer(task).data)

    @action(detail=False, methods=["get"])
    def my_tasks(self, request):
        user = request.user
        try:
            emp = user.employee
            qs = TaskAssignment.objects.filter(tenant=request.tenant, employee=emp).exclude(status="completed")
            return Response(TaskAssignmentSerializer(qs, many=True).data)
        except: return Response([])
