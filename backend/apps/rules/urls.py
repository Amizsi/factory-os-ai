
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("rule-definitions", views.RuleDefinitionViewSet, basename="rule-definitions")
router.register("rule-execution-logs", views.RuleExecutionLogViewSet, basename="rule-execution-logs")
urlpatterns = router.urls
