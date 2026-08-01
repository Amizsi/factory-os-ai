
from rest_framework import serializers
from .models import Employee, EmployeeSkill, EmployeeEducation


class EmployeeSkillSerializer(serializers.ModelSerializer):
    class Meta: model = EmployeeSkill; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class EmployeeEducationSerializer(serializers.ModelSerializer):
    class Meta: model = EmployeeEducation; fields = "__all__"; read_only_fields = ["tenant", "created_at"]


class EmployeeListSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    site_name = serializers.CharField(source="site.name", read_only=True)
    supervisor_name = serializers.CharField(source="supervisor.full_name", read_only=True)
    class Meta:
        model = Employee
        fields = ["id", "code", "first_name", "last_name", "full_name", "position", "site_name",
                  "supervisor_name", "phone", "status", "is_active", "hire_date", "created_at"]


class EmployeeDetailSerializer(serializers.ModelSerializer):
    skills = EmployeeSkillSerializer(many=True, read_only=True)
    education = EmployeeEducationSerializer(many=True, read_only=True)
    full_name = serializers.CharField(read_only=True)
    class Meta:
        model = Employee
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]
