from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count, Avg, Sum
from django.utils import timezone
from .models import Incident, IncidentTimeline, IncidentAttachment, SLA
from .serializers import (
    IncidentListSerializer, IncidentDetailSerializer, IncidentCreateSerializer,
    IncidentTimelineSerializer, IncidentAttachmentSerializer, SLASerializer,
)


class IncidentViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filterset_fields = ["status", "priority", "category", "source", "assigned_to",
                        "sla_breached", "affected_production", "affected_quality", "affected_safety"]
    search_fields = ["title", "description", "root_cause", "resolution"]

    def get_serializer_class(self):
        if self.action == "list":
            return IncidentListSerializer
        if self.action == "create":
            return IncidentCreateSerializer
        return IncidentDetailSerializer

    def get_queryset(self):
        return Incident.objects.filter(tenant=self.request.tenant).select_related(
            "assigned_to", "created_by", "resolved_by"
        )

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def assign(self, request, pk=None):
        incident = self.get_object()
        user_id = request.data.get("user_id")
        if not user_id:
            return Response({"error": "user_id required"}, status=400)
        incident.assigned_to_id = user_id
        incident.assigned_by = request.user
        incident.assigned_at = timezone.now()
        if incident.status == "new":
            incident.status = "assigned"
        incident.save()
        IncidentTimeline.objects.create(
            tenant=request.tenant, incident=incident,
            action="assign", description=f"اختصاص به {incident.assigned_to}",
            user=request.user, new_value=str(user_id),
        )
        return Response(IncidentDetailSerializer(incident).data)

    @action(detail=True, methods=["post"])
    def start(self, request, pk=None):
        incident = self.get_object()
        incident.status = "in_progress"
        incident.save()
        IncidentTimeline.objects.create(
            tenant=request.tenant, incident=incident,
            action="start", description="شروع کار روی حادثه",
            user=request.user,
        )
        return Response(IncidentDetailSerializer(incident).data)

    @action(detail=True, methods=["post"])
    def resolve(self, request, pk=None):
        incident = self.get_object()
        resolution = request.data.get("resolution", "")
        root_cause = request.data.get("root_cause", "")
        actual_cost = request.data.get("actual_cost")
        downtime_minutes = request.data.get("downtime_minutes")

        incident.resolution = resolution
        incident.root_cause = root_cause
        incident.resolved_by = request.user
        incident.resolved_at = timezone.now()
        if actual_cost is not None:
            incident.actual_cost = actual_cost
        if downtime_minutes is not None:
            incident.downtime_minutes = downtime_minutes
        incident.status = "resolved"
        if incident.created_at:
            incident.resolution_time_minutes = int(
                (timezone.now() - incident.created_at).total_seconds() / 60
            )
        incident.save()
        IncidentTimeline.objects.create(
            tenant=request.tenant, incident=incident,
            action="resolve", description="حادثه رفع شد",
            user=request.user,
        )
        return Response(IncidentDetailSerializer(incident).data)

    @action(detail=True, methods=["post"])
    def close(self, request, pk=None):
        incident = self.get_object()
        note = request.data.get("note", "")
        incident.closed_by = request.user
        incident.closed_at = timezone.now()
        incident.closed_note = note
        incident.status = "closed"
        incident.save()
        IncidentTimeline.objects.create(
            tenant=request.tenant, incident=incident,
            action="close", description=note or "حادثه بسته شد",
            user=request.user,
        )
        return Response(IncidentDetailSerializer(incident).data)

    @action(detail=False, methods=["get"])
    def dashboard(self, request):
        tenant = request.tenant
        qs = Incident.objects.filter(tenant=tenant)
        return Response({
            "total": qs.count(),
            "open": qs.filter(status__in=["new", "assigned", "in_progress"]).count(),
            "resolved_today": qs.filter(status="resolved", resolved_at__date=timezone.now().date()).count(),
            "sla_breached": qs.filter(sla_breached=True).count(),
            "by_priority": qs.values("priority").annotate(count=Count("id")),
            "by_category": qs.values("category").annotate(count=Count("id")),
            "total_downtime": qs.aggregate(total=Sum("downtime_minutes"))["total"] or 0,
            "total_cost": qs.aggregate(total=Sum("actual_cost"))["total"] or 0,
            "avg_resolution_time": qs.filter(status="resolved").aggregate(
                avg=Avg("resolution_time_minutes")
            )["avg"] or 0,
        })

    @action(detail=True, methods=["post"])
    def add_timeline(self, request, pk=None):
        incident = self.get_object()
        serializer = IncidentTimelineSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(tenant=request.tenant, incident=incident, user=request.user)
        return Response(serializer.data, status=201)

    @action(detail=True, methods=["get"])
    def timeline(self, request, pk=None):
        incident = self.get_object()
        entries = incident.timeline.all()
        return Response(IncidentTimelineSerializer(entries, many=True).data)


class IncidentTimelineViewSet(viewsets.ModelViewSet):
    serializer_class = IncidentTimelineSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return IncidentTimeline.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class IncidentAttachmentViewSet(viewsets.ModelViewSet):
    serializer_class = IncidentAttachmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return IncidentAttachment.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, uploaded_by=self.request.user)


class SLAViewSet(viewsets.ModelViewSet):
    serializer_class = SLASerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["category", "priority", "is_active"]

    def get_queryset(self):
        return SLA.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)
