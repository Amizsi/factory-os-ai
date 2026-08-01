
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q, Count
from .models import Employee, EmployeeSkill, EmployeeEducation
from .serializers import EmployeeListSerializer, EmployeeDetailSerializer, EmployeeSkillSerializer, EmployeeEducationSerializer


class EmployeeViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filterset_fields = ["site", "position", "status", "department", "production_line", "is_active"]
    search_fields = ["first_name", "last_name", "code", "national_id", "phone"]

    def get_serializer_class(self):
        if self.action == "list": return EmployeeListSerializer
        return EmployeeDetailSerializer

    def get_queryset(self):
        return Employee.objects.filter(tenant=self.request.tenant).select_related("site", "supervisor", "department")

    def perform_create(self, s): s.save(tenant=self.request.tenant)

    @action(detail=False, methods=["get"])
    def org_chart(self, request):
        tenant = request.tenant
        supervisors = Employee.objects.filter(tenant=tenant, supervisor__isnull=True, status="active")
        def build_tree(emp):
            children = Employee.objects.filter(tenant=tenant, supervisor=emp, status="active")
            return {"id": str(emp.id), "name": emp.full_name, "position": emp.get_position_display(),
                    "code": emp.code, "photo": emp.photo, "children": [build_tree(c) for c in children]}
        return Response([build_tree(s) for s in supervisors])

    @action(detail=False, methods=["get"])
    def directory(self, request):
        tenant = request.tenant; q = request.query_params.get("q", "")
        qs = Employee.objects.filter(tenant=tenant, status="active")
        if q: qs = qs.filter(Q(first_name__icontains=q) | Q(last_name__icontains=q) | Q(code__icontains=q))
        return Response(EmployeeListSerializer(qs[:50], many=True).data)


class EmployeeSkillViewSet(viewsets.ModelViewSet):
    serializer_class = EmployeeSkillSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["employee", "level"]
    def get_queryset(self): return EmployeeSkill.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)


class EmployeeEducationViewSet(viewsets.ModelViewSet):
    serializer_class = EmployeeEducationSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["employee"]
    def get_queryset(self): return EmployeeEducation.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant)
