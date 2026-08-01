
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Company, FactorySite, Building, Floor, Department, Section, ProductionHall
from .serializers import (
    CompanySerializer, FactorySiteSerializer, BuildingSerializer, FloorSerializer,
    DepartmentSerializer, SectionSerializer, ProductionHallSerializer, OrgTreeSerializer,
)


class CompanyViewSet(viewsets.ModelViewSet):
    serializer_class = CompanySerializer; permission_classes = [IsAuthenticated]
    def get_queryset(self): return Company.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class FactorySiteViewSet(viewsets.ModelViewSet):
    serializer_class = FactorySiteSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["company"]
    def get_queryset(self): return FactorySite.objects.filter(tenant=self.request.tenant).select_related("company")
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class BuildingViewSet(viewsets.ModelViewSet):
    serializer_class = BuildingSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["site"]
    def get_queryset(self): return Building.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class FloorViewSet(viewsets.ModelViewSet):
    serializer_class = FloorSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["building"]
    def get_queryset(self): return Floor.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class DepartmentViewSet(viewsets.ModelViewSet):
    serializer_class = DepartmentSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["site", "parent"]
    def get_queryset(self): return Department.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class SectionViewSet(viewsets.ModelViewSet):
    serializer_class = SectionSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["department"]
    def get_queryset(self): return Section.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class ProductionHallViewSet(viewsets.ModelViewSet):
    serializer_class = ProductionHallSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["site"]
    def get_queryset(self): return ProductionHall.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class OrgTreeViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    def list(self, request):
        tenant = request.tenant
        data = []
        for site in FactorySite.objects.filter(tenant=tenant):
            site_data = {"id": str(site.id), "type": "site", "name": site.name, "code": site.code, "children": []}
            for hall in ProductionHall.objects.filter(tenant=tenant, site=site):
                site_data["children"].append({"id": str(hall.id), "type": "hall", "name": hall.name, "code": hall.code, "children": []})
            for dept in Department.objects.filter(tenant=tenant, site=site):
                site_data["children"].append({"id": str(dept.id), "type": "department", "name": dept.name, "code": dept.code, "children": []})
            data.append(site_data)
        return Response(data)
