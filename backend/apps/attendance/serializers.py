
from rest_framework import serializers
from .models import AttendanceLog, AttendanceSummary


class AttendanceLogSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    class Meta: model = AttendanceLog; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class AttendanceSummarySerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    class Meta: model = AttendanceSummary; fields = "__all__"; read_only_fields = ["tenant"]
