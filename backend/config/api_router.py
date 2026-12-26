from django.conf import settings
from rest_framework.routers import DefaultRouter
from rest_framework.routers import SimpleRouter

from backend.users.api.views import UserViewSet
from backend.places.views import TagViewSet, TypeViewSet, PlaceViewSet

router = DefaultRouter() if settings.DEBUG else SimpleRouter()

router.register("users", UserViewSet)
router.register("places/tags", TagViewSet)
router.register("places/types", TypeViewSet)
router.register("places/places", PlaceViewSet, basename="places")


app_name = "api"
urlpatterns = router.urls
