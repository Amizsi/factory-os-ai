from rest_framework import serializers
from .models import APIKey, OAuthClient, APIUsageLog


class APIKeySerializer(serializers.ModelSerializer):
    class Meta:
        model = APIKey
        fields = ['id', 'name', 'key_prefix', 'scopes', 'ip_restrictions',
                  'rate_limit_per_minute', 'daily_limit', 'expires_at',
                  'is_active', 'last_used_at', 'created_at']
        read_only_fields = ['key_prefix', 'last_used_at']


class OAuthClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = OAuthClient
        fields = '__all__'


class APIUsageLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = APIUsageLog
        fields = '__all__'
