
from django.contrib import admin
from .models import ProductionLine, WorkCell, MachineGroup, Machine, MachineSensor, MachineDocument
admin.site.register(ProductionLine); admin.site.register(WorkCell); admin.site.register(MachineGroup)
admin.site.register(Machine); admin.site.register(MachineSensor); admin.site.register(MachineDocument)
