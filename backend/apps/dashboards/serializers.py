
from rest_framework import serializers
from .models import Dashboard, Widget, DashboardVersion


class WidgetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Widget
        fields = "__all__"
        read_only_fields = ["tenant", "created_at", "updated_at"]


class DashboardSerializer(serializers.ModelSerializer):
    widgets = WidgetSerializer(many=True, read_only=True)
    created_by_name = serializers.CharField(source="created_by.full_name", read_only=True)

    class Meta:
        model = Dashboard
        fields = "__all__"
        read_only_fields = ["tenant", "version", "created_at", "updated_at"]


class DashboardListSerializer(serializers.ModelSerializer):
    widget_count = serializers.SerializerMethodField()
    created_by_name = serializers.CharField(source="created_by.full_name", read_only=True)

    class Meta:
        model = Dashboard
        fields = ["id", "name", "theme", "auto_refresh", "is_pinned", "is_template", "widget_count", "version", "updated_at", "created_by_name"]

    def get_widget_count(self, obj):
        return obj.widgets.count()


class DashboardDuplicateSerializer(serializers.Serializer):
    name = serializers.CharField()


class DashboardVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = DashboardVersion
        fields = "__all__"
        read_only_fields = ["tenant", "created_at"]


class ShareSerializer(serializers.Serializer):
    users = serializers.ListField(child=serializers.UUIDField(), required=False)
    roles = serializers.ListField(child=serializers.CharField(), required=False)
    is_public = serializers.BooleanField(default=False)
    expiration = serializers.DateTimeField(required=False)
