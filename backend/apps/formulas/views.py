
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Formula, FormulaFunction
from .serializers import (
    FormulaSerializer, FormulaListSerializer,
    FormulaValidateSerializer, FormulaEvaluateSerializer,
    FormulaFunctionSerializer
)


class FormulaViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    search_fields = ["name", "description", "expression"]
    filterset_fields = ["category", "output_type", "is_builtin", "is_published"]

    def get_serializer_class(self):
        if self.action == "list":
            return FormulaListSerializer
        return FormulaSerializer

    def get_queryset(self):
        return Formula.objects.filter(tenant=self.request.tenant) | Formula.objects.filter(is_builtin=True)

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant, created_by=self.request.user)

    @action(detail=False, methods=["post"])
    def validate(self, request):
        serializer = FormulaValidateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Mock validation
        return Response({"valid": True, "errors": []})

    @action(detail=False, methods=["post"])
    def evaluate(self, request):
        serializer = FormulaEvaluateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Mock evaluation
        return Response({"result": None, "expression": serializer.validated_data["expression"]})

    @action(detail=False, methods=["get"])
    def functions(self, request):
        funcs = FormulaFunction.objects.filter(is_active=True)
        return Response(FormulaFunctionSerializer(funcs, many=True).data)


class FormulaFunctionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = FormulaFunctionSerializer

    def get_queryset(self):
        return FormulaFunction.objects.filter(is_active=True)
