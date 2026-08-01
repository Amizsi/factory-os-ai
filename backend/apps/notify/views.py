from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count
from django.utils import timezone
from .models import NotificationTemplate, NotificationChannel, NotificationDispatch, NotificationRule, Subscriber
from .serializers import (
    NotificationTemplateSerializer, NotificationChannelSerializer,
    NotificationDispatchSerializer, NotificationDispatchCreateSerializer,
    NotificationRuleSerializer, SubscriberSerializer,
)


class NotificationTemplateViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationTemplateSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["name", "code", "subject", "body"]

    def get_queryset(self):
        return NotificationTemplate.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class NotificationChannelViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationChannelSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["channel_type", "is_active"]

    def get_queryset(self):
        return NotificationChannel.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class NotificationDispatchViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filterset_fields = ["status", "priority", "channel", "recipient_type"]
    search_fields = ["subject", "body", "recipient_display"]

    def get_serializer_class(self):
        if self.action == "create":
            return NotificationDispatchCreateSerializer
        return NotificationDispatchSerializer

    def get_queryset(self):
        return NotificationDispatch.objects.filter(tenant=self.request.tenant).select_related("channel", "template")

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)

    @action(detail=True, methods=["post"])
    def mark_sent(self, request, pk=None):
        dispatch = self.get_object()
        dispatch.status = "sent"
        dispatch.sent_at = timezone.now()
        dispatch.save()
        return Response(NotificationDispatchSerializer(dispatch).data)

    @action(detail=True, methods=["post"])
    def mark_delivered(self, request, pk=None):
        dispatch = self.get_object()
        dispatch.status = "delivered"
        dispatch.delivered_at = timezone.now()
        dispatch.save()
        return Response(NotificationDispatchSerializer(dispatch).data)

    @action(detail=True, methods=["post"])
    def mark_read(self, request, pk=None):
        dispatch = self.get_object()
        dispatch.status = "read"
        dispatch.read_at = timezone.now()
        dispatch.save()
        return Response(NotificationDispatchSerializer(dispatch).data)

    @action(detail=True, methods=["post"])
    def retry(self, request, pk=None):
        dispatch = self.get_object()
        if dispatch.retry_count >= dispatch.max_retries:
            return Response({"error": "حداکثر تلاش مجدد انجام شده"}, status=400)
        dispatch.status = "pending"
        dispatch.retry_count += 1
        dispatch.error_message = ""
        dispatch.save()
        return Response(NotificationDispatchSerializer(dispatch).data)

    @action(detail=False, methods=["get"])
    def stats(self, request):
        tenant = request.tenant
        qs = NotificationDispatch.objects.filter(tenant=tenant)
        return Response({
            "total": qs.count(),
            "pending": qs.filter(status="pending").count(),
            "sent": qs.filter(status="sent").count(),
            "delivered": qs.filter(status="delivered").count(),
            "failed": qs.filter(status="failed").count(),
            "by_channel": qs.values("channel__name", "channel__channel_type").annotate(
                count=Count("id")
            ),
        })


class NotificationRuleViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationRuleSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["event_type", "event_source", "is_active"]

    def get_queryset(self):
        return NotificationRule.objects.filter(tenant=self.request.tenant)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)


class SubscriberViewSet(viewsets.ModelViewSet):
    serializer_class = SubscriberSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["user__email", "user__first_name", "user__last_name"]

    def get_queryset(self):
        return Subscriber.objects.filter(tenant=self.request.tenant).select_related("user")

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)

    @action(detail=False, methods=["get"])
    def my_prefs(self, request):
        sub, _ = Subscriber.objects.get_or_create(
            tenant=request.tenant, user=request.user,
            defaults={"email": request.user.email},
        )
        return Response(SubscriberSerializer(sub).data)

    @action(detail=False, methods=["post"])
    def update_my_prefs(self, request):
        sub, _ = Subscriber.objects.get_or_create(
            tenant=request.tenant, user=request.user,
        )
        serializer = SubscriberSerializer(sub, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
