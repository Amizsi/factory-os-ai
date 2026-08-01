
from django.contrib import admin
from .models import TaskDefinition, TaskAssignment, TaskChecklist
admin.site.register(TaskDefinition); admin.site.register(TaskAssignment); admin.site.register(TaskChecklist)
