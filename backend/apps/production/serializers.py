
from rest_framework import serializers
from .models import ProductionLine, WorkCell, MachineGroup, Machine, MachineSensor, MachineDocument


class ProductionLineSerializer(serializers.ModelSerializer):
    class Meta: model = ProductionLine; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class WorkCellSerializer(serializers.ModelSerializer):
    class Meta: model = WorkCell; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class MachineGroupSerializer(serializers.ModelSerializer):
    class Meta: model = MachineGroup; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class MachineSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    class Meta: model = Machine; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class MachineSensorSerializer(serializers.ModelSerializer):
    class Meta: model = MachineSensor; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class MachineDocumentSerializer(serializers.ModelSerializer):
    class Meta: model = MachineDocument; fields = "__all__"; read_only_fields = ["tenant", "created_at"]
