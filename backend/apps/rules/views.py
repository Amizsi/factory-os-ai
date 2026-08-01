
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import RuleDefinition, RuleExecutionLog
from .serializers import RuleDefinitionSerializer, RuleExecutionLogSerializer


class RuleDefinitionViewSet(viewsets.ModelViewSet):
    serializer_class = RuleDefinitionSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["trigger_event", "is_active"]; search_fields = ["name", "code"]
    def get_queryset(self): return RuleDefinition.objects.filter(tenant=self.request.tenant)
    def perform_create(self, s): s.save(tenant=self.request.tenant, created_by=self.request.user.employee if hasattr(self.request.user, 'employee') else None)

    @action(detail=True, methods=["post"])
    def toggle(self, request, pk=None):
        rule = self.get_object(); rule.is_active = not rule.is_active; rule.save()
        return Response({"is_active": rule.is_active})

    @action(detail=True, methods=["post"])
    def test(self, request, pk=None):
        rule = self.get_object()
        test_data = request.data
        from .services.rule_engine import evaluate_rule
        result = evaluate_rule(rule, test_data)
        return Response(result)


class RuleExecutionLogViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RuleExecutionLogSerializer; permission_classes = [IsAuthenticated]
    filterset_fields = ["rule", "trigger_event", "matched"]
    def get_queryset(self): return RuleExecutionLog.objects.filter(tenant=self.request.tenant).select_related("rule")
