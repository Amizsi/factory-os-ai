
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count
from .models import ProductionLine, WorkCell, MachineGroup, Machine, MachineSensor, MachineDocument
from .serializers import (
    ProductionLineSerializer, WorkCellSerializer, MachineGroupSerializer,
    MachineSerializer, MachineSensorSerializer, MachineDocumentSerializer,
)


class ProductionLineViewSet(viewsets.ModelViewSet):
    serializer_class = ProductionLineSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["hall", "line_type", "status"]
    def get_queryset(self):
        return ProductionLine.objects.filter(tenant=self.request.tenant).prefetch_related("machines")
    def perform_create(self, s): s.save(tenant=self.request.tenant)

    @action(detail=True, methods=["get"])
    def dashboard(self, request, pk=None):
        line = self.get_object()
        machine_count = line.machines.count()
        active_machines = line.machines.filter(status="running").count()
        return Response({"id": str(line.id), "name": line.name, "machine_count": machine_count,
                         "active_machines": active_machines, "capacity": line.capacity_per_hour})


class WorkCellViewSet(viewsets.ModelViewSet):
    serializer_class = WorkCellSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["line"]
    def get_queryset(self): return WorkCell.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class MachineGroupViewSet(viewsets.ModelViewSet):
    serializer_class = MachineGroupSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["line"]
    def get_queryset(self): return MachineGroup.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class MachineViewSet(viewsets.ModelViewSet):
    serializer_class = MachineSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["line", "group", "status", "brand"]
    search_fields = ["name", "code", "serial", "brand", "model"]
    def get_queryset(self):
        return Machine.objects.filter(tenant=self.request.tenant).select_related("line", "group")
    def perform_create(self, s): s.save(tenant=self.request.tenant)

    @action(detail=True, methods=["post"])
    def status(self, request, pk=None):
        machine = self.get_object(); new_status = request.data.get("status")
        if new_status not in dict(Machine.MACHINE_STATUS): return Response({"error": "Invalid status"}, status=400)
        machine.status = new_status; machine.save()
        return Response(MachineSerializer(machine).data)


class MachineSensorViewSet(viewsets.ModelViewSet):
    serializer_class = MachineSensorSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["machine"]
    def get_queryset(self): return MachineSensor.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class MachineDocumentViewSet(viewsets.ModelViewSet):
    serializer_class = MachineDocumentSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["machine"]
    def get_queryset(self): return MachineDocument.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)
