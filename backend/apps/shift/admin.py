
from django.contrib import admin
from .models import ShiftType, ShiftCalendar, ShiftDate, ShiftAssignment, ShiftSwap, ShiftException
admin.site.register(ShiftType); admin.site.register(ShiftCalendar); admin.site.register(ShiftDate)
admin.site.register(ShiftAssignment); admin.site.register(ShiftSwap); admin.site.register(ShiftException)
