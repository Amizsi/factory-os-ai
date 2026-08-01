
from rest_framework import serializers
from .models import RuleDefinition, RuleExecutionLog


class RuleDefinitionSerializer(serializers.ModelSerializer):
    class Meta: model = RuleDefinition; fields = "__all__"; read_only_fields = ["tenant", "version", "execution_count", "last_executed_at", "created_at"]


class RuleExecutionLogSerializer(serializers.ModelSerializer):
    rule_name = serializers.CharField(source="rule.name", read_only=True)
    class Meta: model = RuleExecutionLog; fields = "__all__"; read_only_fields = ["tenant", "executed_at"]
