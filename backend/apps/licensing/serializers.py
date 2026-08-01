from rest_framework import serializers
from .models import Plan, License, FeatureFlag, TenantFeatureOverride


class PlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plan
        fields = '__all__'


class LicenseSerializer(serializers.ModelSerializer):
    plan_name = serializers.SerializerMethodField()
    days_remaining = serializers.SerializerMethodField()
    is_valid = serializers.SerializerMethodField()

    class Meta:
        model = License
        fields = '__all__'

    def get_plan_name(self, obj):
        return obj.plan.name if obj.plan else '-'

    def get_days_remaining(self, obj):
        return obj.days_remaining

    def get_is_valid(self, obj):
        return obj.is_valid


class FeatureFlagSerializer(serializers.ModelSerializer):
    class Meta:
        model = FeatureFlag
        fields = '__all__'


class TenantFeatureOverrideSerializer(serializers.ModelSerializer):
    feature_code = serializers.SerializerMethodField()
    feature_name = serializers.SerializerMethodField()

    class Meta:
        model = TenantFeatureOverride
        fields = '__all__'

    def get_feature_code(self, obj):
        return obj.feature.code

    def get_feature_name(self, obj):
        return obj.feature.name


class LicenseValidationSerializer(serializers.Serializer):
    is_valid = serializers.BooleanField()
    status = serializers.CharField()
    days_remaining = serializers.IntegerField()
    message = serializers.CharField()
    features = serializers.DictField()
