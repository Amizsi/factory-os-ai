
from django.contrib import admin
from .models import Product, ProductCategory, Recipe, BOM, Material, MaterialBatch, WorkOrder, ProductionRecord, ProductionDowntime, QualityCheck
admin.site.register(Product); admin.site.register(ProductCategory); admin.site.register(Recipe)
admin.site.register(BOM); admin.site.register(Material); admin.site.register(MaterialBatch)
admin.site.register(WorkOrder); admin.site.register(ProductionRecord); admin.site.register(ProductionDowntime); admin.site.register(QualityCheck)
