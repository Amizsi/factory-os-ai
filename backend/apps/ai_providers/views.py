# Phase 5 — Views
import uuid
from rest_framework import viewsets, status, mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import (
    Provider, Analysis, ChatSession, ChatMessage,
    PredictionModel, PredictionResult, RCAAnalysis,
    ExportJob, ExportTemplate, ReportTemplate, ReportSchedule, ShareLink
)
from .serializers import (
    ProviderSerializer, ProviderWriteSerializer,
    AnalysisSerializer, ChatSessionSerializer, ChatMessageSerializer,
    PredictionModelSerializer, PredictionResultSerializer, RCAAnalysisSerializer,
    ExportJobSerializer, ExportTemplateSerializer,
    ReportTemplateSerializer, ReportScheduleSerializer, ShareLinkSerializer
)


# ─── Provider ───────────────────────────────────────────────
class ProviderViewSet(viewsets.ModelViewSet):
    queryset = Provider.objects.all()
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return ProviderWriteSerializer
        return ProviderSerializer

    @action(detail=False, methods=["post"])
    def test(self, request):
        serializer = ProviderWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # TODO: actual test connection
        return Response({"status": "ok", "message": "اتصال با موفقیت برقرار شد"})

    @action(detail=False, methods=["post"])
    def health_check(self, request):
        results = []
        for provider in Provider.objects.filter(is_active=True):
            # TODO: actual health check
            results.append({"id": str(provider.id), "name": provider.name, "status": "ok"})
        return Response({"results": results})


# ─── Analytics ──────────────────────────────────────────────
class AnalysisViewSet(viewsets.ModelViewSet):
    queryset = Analysis.objects.all()
    serializer_class = AnalysisSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=["post"])
    def run(self, request):
        'Run a new analysis'
        data = request.data.copy()
        data["user"] = request.user.id if request.user.is_authenticated else None
        # TODO: Execute actual analysis
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=["post"])
    def compare(self, request):
        'Compare two analyses'
        ids = request.data.get("ids", [])
        analyses = Analysis.objects.filter(id__in=ids)
        serializer = self.get_serializer(analyses, many=True)
        return Response(serializer.data)


# ─── Copilot ────────────────────────────────────────────────
class ChatSessionViewSet(viewsets.ModelViewSet):
    queryset = ChatSession.objects.all()
    serializer_class = ChatSessionSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=["post"])
    def send_message(self, request, pk=None):
        session = self.get_object()
        content = request.data.get("content", "")
        provider = request.data.get("provider", None)
        # Create user message
        user_msg = ChatMessage.objects.create(
            session=session, role="user", content=content
        )
        # TODO: Actual AI response
        ai_msg = ChatMessage.objects.create(
            session=session, role="assistant",
            content=f"پاسخ به: {content}",
            provider_used=provider or "system",
        )
        session.total_messages = session.messages.count()
        session.save()
        return Response(ChatMessageSerializer(ai_msg).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def generate_title(self, request, pk=None):
        session = self.get_object()
        # TODO: AI-generated title from first message
        if not session.title:
            session.title = f"Chat {session.created_at.strftime('%Y-%m-%d %H:%M')}"
            session.save()
        return Response({"title": session.title})


class ChatMessageViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ChatMessage.objects.all()
    serializer_class = ChatMessageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        session_id = self.request.query_params.get("session")
        if session_id:
            qs = qs.filter(session_id=session_id)
        return qs


# ─── Predictions ────────────────────────────────────────────
class PredictionModelViewSet(viewsets.ModelViewSet):
    queryset = PredictionModel.objects.all()
    serializer_class = PredictionModelSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=["post"])
    def train(self, request, pk=None):
        model = self.get_object()
        # TODO: Actual training
        model.last_trained_at = timezone.now()
        model.save()
        return Response({"status": "training_started"})

    @action(detail=True, methods=["post"])
    def predict(self, request, pk=None):
        model = self.get_object()
        # TODO: Actual prediction
        return Response({"status": "ok", "prediction": None})


class PredictionResultViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = PredictionResult.objects.all()
    serializer_class = PredictionResultSerializer
    permission_classes = [IsAuthenticated]


# ─── RCA ────────────────────────────────────────────────────
class RCAAnalysisViewSet(viewsets.ModelViewSet):
    queryset = RCAAnalysis.objects.all()
    serializer_class = RCAAnalysisSerializer
    permission_classes = [IsAuthenticated]


# ─── Export ─────────────────────────────────────────────────
class ExportJobViewSet(viewsets.ModelViewSet):
    queryset = ExportJob.objects.all()
    serializer_class = ExportJobSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=["get"])
    def download(self, request, pk=None):
        job = self.get_object()
        # TODO: Serve file
        return Response({"url": job.file_path})


class ExportTemplateViewSet(viewsets.ModelViewSet):
    queryset = ExportTemplate.objects.all()
    serializer_class = ExportTemplateSerializer
    permission_classes = [IsAuthenticated]


# ─── Reports ────────────────────────────────────────────────
class ReportTemplateViewSet(viewsets.ModelViewSet):
    queryset = ReportTemplate.objects.all()
    serializer_class = ReportTemplateSerializer
    permission_classes = [IsAuthenticated]


class ReportScheduleViewSet(viewsets.ModelViewSet):
    queryset = ReportSchedule.objects.all()
    serializer_class = ReportScheduleSerializer
    permission_classes = [IsAuthenticated]


# ─── Share ──────────────────────────────────────────────────
class ShareLinkViewSet(mixins.CreateModelMixin,
                       mixins.RetrieveModelMixin,
                       mixins.DestroyModelMixin,
                       mixins.ListModelMixin,
                       viewsets.GenericViewSet):
    queryset = ShareLink.objects.all()
    serializer_class = ShareLinkSerializer
    permission_classes = [IsAuthenticated]
