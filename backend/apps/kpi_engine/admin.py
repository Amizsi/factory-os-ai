
from django.contrib import admin
from .models import KPIDefinition, KPIInstance, KPIHistory, KPITarget
admin.site.register(KPIDefinition); admin.site.register(KPIInstance); admin.site.register(KPITarget)
