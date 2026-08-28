from django.urls import include, path
from rest_framework.routers import DefaultRouter

from packing.views import (
    BoxRecommendationViewSet,
    BoxViewSet,
    OrderViewSet,
    PackingConfigViewSet,
    ProductViewSet,
)

router = DefaultRouter()
router.register(r"products", ProductViewSet, basename="product")
router.register(r"boxes", BoxViewSet, basename="box")
router.register(r"orders", OrderViewSet, basename="order")
router.register(r"recommendations", BoxRecommendationViewSet, basename="recommendation")
router.register(r"configs", PackingConfigViewSet, basename="config")

urlpatterns = [
    path("", include(router.urls)),
]
