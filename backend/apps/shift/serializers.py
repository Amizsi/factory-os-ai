
from rest_framework import serializers
from .models import ShiftType, ShiftCalendar, ShiftDate, ShiftAssignment, ShiftSwap, ShiftException


class ShiftTypeSerializer(serializers.ModelSerializer):
    class Meta: model = ShiftType; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class ShiftCalendarSerializer(serializers.ModelSerializer):
    class Meta: model = ShiftCalendar; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class ShiftDateSerializer(serializers.ModelSerializer):
    shift_type_name = serializers.CharField(source="shift_type.name", read_only=True)
    class Meta: model = ShiftDate; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class ShiftAssignmentSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    shift_date_str = serializers.CharField(source="shift_date.date", read_only=True)
    class Meta: model = ShiftAssignment; fields = "__all__"; read_only_fields = ["tenant", "assigned_at"]


class ShiftSwapSerializer(serializers.ModelSerializer):
    class Meta: model = ShiftSwap; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class ShiftExceptionSerializer(serializers.ModelSerializer):
    class Meta: model = ShiftException; fields = "__all__"; read_only_fields = ["tenant", "created_at"]
