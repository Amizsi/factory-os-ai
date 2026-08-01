from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count, Q
from django.utils import timezone
from .models import AlarmRule, AlarmEvent, AlarmEscalation, AlarmShelve, LockScreenSession
from .serializers import (
    AlarmRuleSerializer, AlarmRuleListSerializer,
    AlarmEventSerializer, AlarmEventAcknowledgeSerializer, AlarmEventResolveSerializer,
    AlarmEscalationSerializer, AlarmShelveSerializer,
    LockScreenSessionSerializer, LockScreenResolveSerializer,
)


class AlarmRuleViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filterset_fields = ["severity", "category", "source", "is_active", "is_template"]
    search_fields = ["name", "code", "description"]

    def get_serializer_class(self):
        if self.action == "list":
            return AlarmRuleListSerializer
        return AlarmRuleSerializer

    def get_queryset(self):
        return AlarmRule.objects.filter(tenant=self.request.tenant).annotate(
            event_count=Count("events", filter=Q(events__status="active"))
        )

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    def perform_update(self, serializer):
        serializer.save(updated_by=self.request.user)

    @action(detail=True, methods=["post"])
    def toggle(self, request, pk=None):
        rule = self.get_object()
        rule.is_active = not rule.is_active
        rule.save(update_fields=["is_active"])
        return Response({"is_active": rule.is_active})

    @action(detail=False, methods=["get"])
    def dashboard(self, request):
        tenant = request.tenant
        total_rules = AlarmRule.objects.filter(tenant=tenant).count()
        active_rules = AlarmRule.objects.filter(tenant=tenant, is_active=True).count()
        total_events = AlarmEvent.objects.filter(tenant=tenant).count()
        active_events = AlarmEvent.objects.filter(tenant=tenant, status="active").count()
        by_severity = (
            AlarmEvent.objects.filter(tenant=tenant)
            .values("severity")
            .annotate(count=Count("id"))
        )
        return Response({
            "total_rules": total_rules,
            "active_rules": active_rules,
            "total_events": total_events,
            "active_events": active_events,
            "by_severity": by_severity,
        })


class AlarmEventViewSet(viewsets.ModelViewSet):
    serializer_class = AlarmEventSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["rule", "severity", "status", "source"]
    search_fields = ["message", "source_name"]

    def get_queryset(self):
        return AlarmEvent.objects.filter(tenant=self.request.tenant).select_related("rule")

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)

    @action(detail=True, methods=["post"])
    def acknowledge(self, request, pk=None):
        event = self.get_object()
        if event.status not in ("active",):
            return Response({"error": "فقط رویدادهای فعال قابل تأیید هستند"}, status=400)
        event.status = "acknowledged"
        event.acknowledged_by = request.user
        event.acknowledged_at = timezone.now()
        event.save()
        return Response(AlarmEventSerializer(event).data)

    @action(detail=True, methods=["post"])
    def resolve(self, request, pk=None):
        event = self.get_object()
        if event.status in ("resolved", "disabled"):
            return Response({"error": "رویداد قبلاً رفع شده"}, status=400)
        serializer = AlarmEventResolveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        event.status = "resolved"
        event.resolved_by = request.user
        event.resolved_at = timezone.now()
        event.resolved_note = serializer.validated_data.get("note", "")
        if event.fired_at:
            event.duration_seconds = int((timezone.now() - event.fired_at).total_seconds())
        event.save()
        return Response(AlarmEventSerializer(event).data)

    @action(detail=True, methods=["post"])
    def shelve(self, request, pk=None):
        event = self.get_object()
        expires_in = request.data.get("expires_in_minutes", 60)
        event.status = "shelved"
        event.save()
        AlarmShelve.objects.create(
            tenant=request.tenant,
            rule=event.rule,
            shelved_by=request.user,
            reason=request.data.get("reason", ""),
            expires_at=timezone.now() + timezone.timedelta(minutes=int(expires_in)),
        )
        return Response(AlarmEventSerializer(event).data)

    @action(detail=False, methods=["get"])
    def timeline(self, request):
        limit = int(request.query_params.get("limit", 50))
        events = self.get_queryset().order_by("-fired_at")[:limit]
        return Response(AlarmEventSerializer(events, many=True).data)

    @action(detail=False, methods=["get"])
    def stats(self, request):
        tenant = request.tenant
        today = timezone.now().date()
        return Response({
            "active": AlarmEvent.objects.filter(tenant=tenant, status="active").count(),
            "acknowledged": AlarmEvent.objects.filter(tenant=tenant, status="acknowledged").count(),
            "resolved_today": AlarmEvent.objects.filter(
                tenant=tenant, status="resolved", resolved_at__date=today
            ).count(),
            "total_today": AlarmEvent.objects.filter(tenant=tenant, fired_at__date=today).count(),
        })


class AlarmEscalationViewSet(viewsets.ModelViewSet):
    serializer_class = AlarmEscalationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return AlarmEscalation.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class AlarmShelveViewSet(viewsets.ModelViewSet):
    serializer_class = AlarmShelveSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return AlarmShelve.objects.filter(tenant=self.request.tenant, is_active=True)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class LockScreenSessionViewSet(viewsets.ModelViewSet):
    serializer_class = LockScreenSessionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return LockScreenSession.objects.filter(tenant=self.request.tenant, user=self.request.user)

    @action(detail=True, methods=["post"])
    def resolve_lock(self, request, pk=None):
        session = self.get_object()
        serializer = LockScreenResolveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        if data.get("photo_url"):
            session.photo_url = data["photo_url"]
            session.photo_required = True
        if data.get("signature_url"):
            session.signature_url = data["signature_url"]
            session.signature_required = True
        if data.get("supervisor_id"):
            session.supervisor_id = data["supervisor_id"]
            session.supervisor_approved_at = timezone.now()
        if data.get("qr_scanned"):
            session.qr_scanned = True
        session.note = data.get("note", "")
        session.is_resolved = True
        session.resolved_at = timezone.now()
        session.save()
        return Response(LockScreenSessionSerializer(session).data)
