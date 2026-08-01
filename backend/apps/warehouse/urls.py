
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("data-sources", views.DataSourceViewSet, basename="data-sources")
router.register("datasets", views.DatasetViewSet, basename="datasets")
router.register("saved-queries", views.SavedQueryViewSet, basename="saved-queries")
urlpatterns = router.urls
