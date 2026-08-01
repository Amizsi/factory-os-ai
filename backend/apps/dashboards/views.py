
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import Dashboard, Widget, DashboardVersion
from .serializers import (
    DashboardSerializer, DashboardListSerializer,
    WidgetSerializer, DashboardDuplicateSerializer,
    DashboardVersionSerializer, ShareSerializer
)


class DashboardViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    search_fields = ["name", "description"]

    def get_serializer_class(self):
        if self.action == "list":
            return DashboardListSerializer
        return DashboardSerializer

    def get_queryset(self):
        return Dashboard.objects.filter(tenant=self.request.tenant).prefetch_related("widgets")

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def duplicate(self, request, pk=None):
        original = self.get_object()
        serializer = DashboardDuplicateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Copy dashboard with widgets
        new_dash = Dashboard.objects.create(
            tenant=request.tenant, name=serializer.validated_data["name"],
            description=original.description, theme=original.theme,
            layout=original.layout, columns=original.columns,
            row_height=original.row_height, created_by=request.user,
        )
        for widget in original.widgets.all():
            Widget.objects.create(
                dashboard=new_dash, tenant=request.tenant,
                widget_type=widget.widget_type, title=widget.title,
                config=widget.config, data_config=widget.data_config,
                position=widget.position, size=widget.size,
            )
        return Response(DashboardSerializer(new_dash).data, status=201)

    @action(detail=True, methods=["post"])
    def save_version(self, request, pk=None):
        dashboard = self.get_object()
        current_version = dashboard.version
        new_version = current_version + 1
        DashboardVersion.objects.create(
            dashboard=dashboard, tenant=request.tenant,
            version=new_version, layout=dashboard.layout,
            widgets=list(dashboard.widgets.values()),
            created_by=request.user,
        )
        dashboard.version = new_version
        dashboard.save()
        return Response({"version": new_version})

    @action(detail=True, methods=["get"])
    def versions(self, request, pk=None):
        versions = DashboardVersion.objects.filter(dashboard=self.get_object())
        return Response(DashboardVersionSerializer(versions, many=True).data)

    @action(detail=True, methods=["post"])
    def share(self, request, pk=None):
        serializer = ShareSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response({"status": "shared", **serializer.validated_data})

    @action(detail=True, methods=["get"])
    def fullscreen(self, request, pk=None):
        dashboard = self.get_object()
        return Response(DashboardSerializer(dashboard).data)


class WidgetViewSet(viewsets.ModelViewSet):
    serializer_class = WidgetSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Widget.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)
