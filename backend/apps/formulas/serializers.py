
from rest_framework import serializers
from .models import Formula, FormulaFunction


class FormulaSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source="created_by.full_name", read_only=True)

    class Meta:
        model = Formula
        fields = "__all__"
        read_only_fields = ["tenant", "version", "created_at", "updated_at"]


class FormulaListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Formula
        fields = ["id", "name", "category", "output_type", "is_builtin", "is_published", "version", "updated_at"]


class FormulaValidateSerializer(serializers.Serializer):
    expression = serializers.CharField()
    parameters = serializers.JSONField(required=False)


class FormulaEvaluateSerializer(serializers.Serializer):
    expression = serializers.CharField()
    data = serializers.JSONField(required=False)
    parameters = serializers.JSONField(required=False)


class FormulaFunctionSerializer(serializers.ModelSerializer):
    class Meta:
        model = FormulaFunction
        fields = "__all__"
