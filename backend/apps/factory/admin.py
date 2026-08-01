
from django.contrib import admin
from .models import Company, FactorySite, Building, Floor, Department, Section, ProductionHall
admin.site.register(Company); admin.site.register(FactorySite); admin.site.register(Building)
admin.site.register(Floor); admin.site.register(Department); admin.site.register(Section); admin.site.register(ProductionHall)
