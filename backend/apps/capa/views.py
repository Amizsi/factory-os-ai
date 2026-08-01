from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count, Avg, Sum
from django.utils import timezone
from .models import CAPARequest, CAPAAction, CAPAAttachment, CAPATimeline
from .serializers import (
    CAPARequestListSerializer, CAPARequestDetailSerializer, CAPARequestCreateSerializer,
    CAPAActionSerializer, CAPAAttachmentSerializer, CAPATimelineSerializer,
)


class CAPARequestViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filterset_fields = ["status", "capa_type", "priority", "source", "assigned_to",
                        "is_effective", "department"]
    search_fields = ["title", "description", "problem_description", "root_cause"]

    def get_serializer_class(self):
        if self.action == "list":
            return CAPARequestListSerializer
        if self.action == "create":
            return CAPARequestCreateSerializer
        return CAPARequestDetailSerializer

    def get_queryset(self):
        return CAPARequest.objects.filter(tenant=self.request.tenant).select_related(
            "assigned_to", "created_by", "incident"
        )

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        capa = self.get_object()
        if capa.status != "draft":
            return Response({"error": "فقط پیش‌نویس‌ها قابل ارسال هستند"}, status=400)
        capa.status = "open"
        capa.save()
        CAPATimeline.objects.create(
            tenant=request.tenant, capa=capa,
            action="submit", description="CAPA ارسال شد",
            user=request.user,
        )
        return Response(CAPARequestDetailSerializer(capa).data)

    @action(detail=True, methods=["post"])
    def start(self, request, pk=None):
        capa = self.get_object()
        capa.status = "in_progress"
        capa.assigned_to = request.user
        capa.assigned_at = timezone.now()
        capa.save()
        CAPATimeline.objects.create(
            tenant=request.tenant, capa=capa,
            action="start", description="شروع کار روی CAPA",
            user=request.user,
        )
        return Response(CAPARequestDetailSerializer(capa).data)

    @action(detail=True, methods=["post"])
    def submit_for_review(self, request, pk=None):
        capa = self.get_object()
        capa.status = "review"
        capa.save()
        CAPATimeline.objects.create(
            tenant=request.tenant, capa=capa,
            action="submit_review", description="CAPA برای بررسی ارسال شد",
            user=request.user,
        )
        return Response(CAPARequestDetailSerializer(capa).data)

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        capa = self.get_object()
        if capa.status != "review":
            return Response({"error": "CAPA در وضعیت بررسی نیست"}, status=400)
        capa.status = "approved"
        capa.reviewed_by = request.user
        capa.reviewed_at = timezone.now()
        capa.review_notes = request.data.get("notes", "")
        capa.save()
        CAPATimeline.objects.create(
            tenant=request.tenant, capa=capa,
            action="approve", description="CAPA تأیید شد",
            user=request.user,
        )
        return Response(CAPARequestDetailSerializer(capa).data)

    @action(detail=True, methods=["post"])
    def implement(self, request, pk=None):
        capa = self.get_object()
        capa.status = "implemented"
        capa.implemented_date = timezone.now()
        capa.save()
        CAPATimeline.objects.create(
            tenant=request.tenant, capa=capa,
            action="implement", description="CAPA اجرا شد",
            user=request.user,
        )
        return Response(CAPARequestDetailSerializer(capa).data)

    @action(detail=True, methods=["post"])
    def verify(self, request, pk=None):
        capa = self.get_object()
        score = request.data.get("effectiveness_score")
        is_effective = request.data.get("is_effective", False)
        notes = request.data.get("notes", "")
        method = request.data.get("verification_method", "")

        capa.status = "verified" if is_effective else "implemented"
        capa.is_effective = is_effective
        capa.effectiveness_score = score
        capa.effectiveness_notes = notes
        capa.verification_method = method
        capa.verified_by = request.user
        capa.verified_date = timezone.now()
        capa.save()
        CAPATimeline.objects.create(
            tenant=request.tenant, capa=capa,
            action="verify",
            description="تأیید اثربخشی: " + ("موثر" if is_effective else "غیرموثر"),
            user=request.user,
        )
        return Response(CAPARequestDetailSerializer(capa).data)

    @action(detail=True, methods=["post"])
    def close(self, request, pk=None):
        capa = self.get_object()
        capa.status = "closed"
        capa.closed_date = timezone.now()
        capa.save()
        CAPATimeline.objects.create(
            tenant=request.tenant, capa=capa,
            action="close", description="CAPA بسته شد",
            user=request.user,
        )
        return Response(CAPARequestDetailSerializer(capa).data)

    @action(detail=False, methods=["get"])
    def dashboard(self, request):
        tenant = request.tenant
        qs = CAPARequest.objects.filter(tenant=tenant)
        return Response({
            "total": qs.count(),
            "open": qs.filter(status__in=["draft", "open", "in_progress"]).count(),
            "closed": qs.filter(status="closed").count(),
            "verified_effective": qs.filter(is_effective=True).count(),
            "by_type": qs.values("capa_type").annotate(count=Count("id")),
            "by_status": qs.values("status").annotate(count=Count("id")),
            "by_priority": qs.values("priority").annotate(count=Count("id")),
            "total_cost": qs.aggregate(total=Sum("actual_cost"))["total"] or 0,
            "total_savings": qs.aggregate(total=Sum("savings"))["total"] or 0,
        })


class CAPAActionViewSet(viewsets.ModelViewSet):
    serializer_class = CAPAActionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return CAPAAction.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        action = self.get_object()
        action.status = "completed"
        action.completed_at = timezone.now()
        action.completed_by = request.user
        action.notes = request.data.get("notes", "")
        action.save()
        return Response(CAPAActionSerializer(action).data)


class CAPAAttachmentViewSet(viewsets.ModelViewSet):
    serializer_class = CAPAAttachmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return CAPAAttachment.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, uploaded_by=self.request.user)


class CAPATimelineViewSet(viewsets.ModelViewSet):
    serializer_class = CAPATimelineSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return CAPATimeline.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)
