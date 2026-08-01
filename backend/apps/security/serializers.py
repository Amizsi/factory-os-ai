from rest_framework import serializers
from .models import SecurityPolicy, IPWhitelist, IPBlacklist


class SecurityPolicySerializer(serializers.ModelSerializer):
    class Meta:
        model = SecurityPolicy
        fields = '__all__'


class IPWhitelistSerializer(serializers.ModelSerializer):
    class Meta:
        model = IPWhitelist
        fields = '__all__'


class IPBlacklistSerializer(serializers.ModelSerializer):
    class Meta:
        model = IPBlacklist
        fields = '__all__'
