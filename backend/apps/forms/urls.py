
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("forms", views.FormViewSet, basename="forms")
router.register("form-fields", views.FormFieldViewSet, basename="form-fields")
router.register("form-submissions", views.FormSubmissionViewSet, basename="form-submissions")
urlpatterns = router.urls
