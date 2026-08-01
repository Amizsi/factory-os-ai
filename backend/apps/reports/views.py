
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import Report, ReportExecution, ReportTemplate, ReportSchedule
from .serializers import (
    ReportSerializer, ReportListSerializer,
    ReportExecutionSerializer, ReportTemplateSerializer,
    ReportGenerateSerializer, ReportScheduleSerializer
)


class ReportViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    search_fields = ["name", "description", "category"]

    def get_serializer_class(self):
        if self.action == "list":
            return ReportListSerializer
        return ReportSerializer

    def get_queryset(self):
        return Report.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def generate(self, request, pk=None):
        report = self.get_object()
        serializer = ReportGenerateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Queue generation task
        execution = ReportExecution.objects.create(
            report=report, tenant=request.tenant,
            status="running", started_at=timezone.now(),
            triggered_by=request.user,
        )
        # Mock completion
        execution.status = "completed"
        execution.completed_at = timezone.now()
        execution.duration_seconds = 5
        execution.output_url = f"/reports/output/{report.id}.{serializer.validated_data.get('format', report.format)}"
        execution.save()
        report.last_generated_at = timezone.now()
        report.save()
        return Response(ReportExecutionSerializer(execution).data)

    @action(detail=True, methods=["post"])
    def schedule(self, request, pk=None):
        report = self.get_object()
        serializer = ReportScheduleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        report.schedule = serializer.validated_data["schedule"]
        report.cron_expression = serializer.validated_data.get("cron_expression", "")
        report.recipients = serializer.validated_data.get("recipients", [])
        report.save()
        return Response({"status": "scheduled", "schedule": report.schedule})

    @action(detail=True, methods=["delete"])
    def unschedule(self, request, pk=None):
        report = self.get_object()
        report.schedule = ReportSchedule.NONE
        report.cron_expression = ""
        report.save()
        return Response({"status": "unscheduled"})

    @action(detail=True, methods=["get"])
    def executions(self, request, pk=None):
        executions = ReportExecution.objects.filter(report=self.get_object())
        return Response(ReportExecutionSerializer(executions, many=True).data)


class ReportTemplateViewSet(viewsets.ModelViewSet):
    serializer_class = ReportTemplateSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ReportTemplate.objects.all()

    def perform_create(self, serializer):
        serializer.save()
