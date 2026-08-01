
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("shift-types", views.ShiftTypeViewSet, basename="shift-types")
router.register("shift-calendars", views.ShiftCalendarViewSet, basename="shift-calendars")
router.register("shift-dates", views.ShiftDateViewSet, basename="shift-dates")
router.register("shift-assignments", views.ShiftAssignmentViewSet, basename="shift-assignments")
router.register("shift-swaps", views.ShiftSwapViewSet, basename="shift-swaps")
router.register("shift-exceptions", views.ShiftExceptionViewSet, basename="shift-exceptions")
urlpatterns = router.urls
