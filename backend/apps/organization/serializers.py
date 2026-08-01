from rest_framework import serializers
from .models import OrganizationalUnit, Position


class OrganizationalUnitSerializer(serializers.ModelSerializer):
    children_count = serializers.SerializerMethodField()
    member_count = serializers.SerializerMethodField()
    has_children = serializers.SerializerMethodField()

    class Meta:
        model = OrganizationalUnit
        fields = ['id', 'name', 'code', 'description', 'unit_type',
                  'parent_id', 'manager_id', 'level', 'order',
                  'is_active', 'children_count', 'member_count',
                  'has_children', 'created_at']

    def get_children_count(self, obj):
        return obj.children.count()

    def get_member_count(self, obj):
        return obj.positions.filter(is_active=True).count()

    def get_has_children(self, obj):
        return obj.children.exists()


class OrganizationalUnitTreeSerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()
    manager_name = serializers.SerializerMethodField()

    class Meta:
        model = OrganizationalUnit
        fields = ['id', 'name', 'code', 'unit_type', 'level', 'order',
                  'manager_name', 'children']

    def get_children(self, obj):
        children = obj.children.filter(is_active=True).order_by('order')
        return OrganizationalUnitTreeSerializer(children, many=True).data

    def get_manager_name(self, obj):
        return obj.manager.full_name if obj.manager else None


class PositionSerializer(serializers.ModelSerializer):
    user_name = serializers.SerializerMethodField()
    unit_name = serializers.SerializerMethodField()

    class Meta:
        model = Position
        fields = '__all__'

    def get_user_name(self, obj):
        return obj.user.full_name if obj.user else '-'

    def get_unit_name(self, obj):
        return obj.unit.name
