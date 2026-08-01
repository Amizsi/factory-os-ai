
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db.models import Sum, Count, Avg
from apps.personnel.models import Employee
from .models import AttendanceLog, AttendanceSummary
from .serializers import AttendanceLogSerializer, AttendanceSummarySerializer


class AttendanceLogViewSet(viewsets.ModelViewSet):
    serializer_class = AttendanceLogSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["employee", "shift_date", "method", "status", "clock_in"]
    def get_queryset(self): return AttendanceLog.objects.filter(tenant=self.request.tenant).select_related("employee")
    def perform_create(self, s): s.save(tenant=self.request.tenant)

    @action(detail=False, methods=["post"])
    def clock_in(self, request):
        employee_id = request.data.get("employee_id")
        method = request.data.get("method", "manual")
        lat = request.data.get("lat"); lng = request.data.get("lng")
        photo = request.data.get("photo_url", "")
        employee = get_object_or_404(Employee, id=employee_id, tenant=request.tenant)
        log = AttendanceLog.objects.create(tenant=request.tenant, employee=employee,
            clock_in=timezone.now(), method=method, lat=lat, lng=lng, photo_url=photo)
        return Response(AttendanceLogSerializer(log).data, status=201)

    @action(detail=False, methods=["post"])
    def clock_out(self, request):
        employee_id = request.data.get("employee_id")
        log = AttendanceLog.objects.filter(tenant=request.tenant, employee_id=employee_id, clock_out__isnull=True).last()
        if not log: return Response({"error": "No active clock-in found"}, status=400)
        log.clock_out = timezone.now(); log.save()
        return Response(AttendanceLogSerializer(log).data)

    @action(detail=False, methods=["get"])
    def board(self, request):
        tenant = request.tenant; today = timezone.now().date()
        logs = AttendanceLog.objects.filter(tenant=tenant, clock_in__date=today).select_related("employee")
        return Response(AttendanceLogSerializer(logs, many=True).data)


class AttendanceSummaryViewSet(viewsets.ModelViewSet):
    serializer_class = AttendanceSummarySerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["employee", "date", "status"]
    def get_queryset(self): return AttendanceSummary.objects.filter(tenant=self.request.tenant).select_related("employee")
