
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import ShiftType, ShiftCalendar, ShiftDate, ShiftAssignment, ShiftSwap, ShiftException
from .serializers import (
    ShiftTypeSerializer, ShiftCalendarSerializer, ShiftDateSerializer,
    ShiftAssignmentSerializer, ShiftSwapSerializer, ShiftExceptionSerializer,
)


class ShiftTypeViewSet(viewsets.ModelViewSet):
    serializer_class = ShiftTypeSerializer; permission_classes = [IsAuthenticated]
    def get_queryset(self): return ShiftType.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class ShiftCalendarViewSet(viewsets.ModelViewSet):
    serializer_class = ShiftCalendarSerializer; permission_classes = [IsAuthenticated]
    def get_queryset(self): return ShiftCalendar.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class ShiftDateViewSet(viewsets.ModelViewSet):
    serializer_class = ShiftDateSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["calendar", "shift_type", "date", "is_holiday"]
    def get_queryset(self): return ShiftDate.objects.filter(tenant=self.request.tenant).select_related("shift_type")
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class ShiftAssignmentViewSet(viewsets.ModelViewSet):
    serializer_class = ShiftAssignmentSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["shift_date", "employee", "production_line", "machine"]
    def get_queryset(self):
        return ShiftAssignment.objects.filter(tenant=self.request.tenant).select_related("employee", "shift_date")
    def perform_create(self, s): s.save(tenant=self.request.tenant)

    @action(detail=False, methods=["post"])
    def auto_assign(self, request):
        from .services import auto_assign_shifts
        result = auto_assign_shifts(request.tenant, request.data)
        return Response(result)


class ShiftSwapViewSet(viewsets.ModelViewSet):
    serializer_class = ShiftSwapSerializer; permission_classes = [IsAuthenticated]
    def get_queryset(self): return ShiftSwap.objects.filter(tenant=self.request.tenant)

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        swap = self.get_object(); swap.status = "approved"; swap.approved_by = request.user.employee; swap.save()
        return Response(ShiftSwapSerializer(swap).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        swap = self.get_object(); swap.status = "rejected"; swap.save()
        return Response(ShiftSwapSerializer(swap).data)


class ShiftExceptionViewSet(viewsets.ModelViewSet):
    serializer_class = ShiftExceptionSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["employee", "exception_type", "status"]
    def get_queryset(self): return ShiftException.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)
