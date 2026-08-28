from django.shortcuts import render
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response


def dashboard_view(request):
    return render(request, "dashboard.html")


from packing.models import (
    Box,
    BoxRecommendation,
    Order,
    PackingConfig,
    Product,
    RecommendationOverride,
)
from packing.serializers import (
    BoxRecommendationSerializer,
    BoxSerializer,
    OrderSerializer,
    PackingConfigSerializer,
    ProductSerializer,
    RecommendationOverrideSerializer,
)
from packing.services.recommender import BoxRecommendationService


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all().order_by("sku")
    serializer_class = ProductSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["sku"]
    ordering_fields = ["sku", "weight_kg", "length_cm", "created_at"]

    def get_queryset(self):
        queryset = super().get_queryset()
        is_fragile = self.request.query_params.get("is_fragile")
        if is_fragile is not None:
            queryset = queryset.filter(is_fragile=is_fragile.lower() in ["true", "1"])

        is_stackable = self.request.query_params.get("is_stackable")
        if is_stackable is not None:
            queryset = queryset.filter(is_stackable=is_stackable.lower() in ["true", "1"])

        return queryset


class BoxViewSet(viewsets.ModelViewSet):
    queryset = Box.objects.all().order_by("cost")
    serializer_class = BoxSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name"]
    ordering_fields = ["cost", "max_weight_kg", "internal_length_cm", "name"]

    def get_queryset(self):
        queryset = super().get_queryset()
        is_active = self.request.query_params.get("is_active")
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() in ["true", "1"])

        return queryset


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.prefetch_related("items__product", "recommendation__lines__box").all().order_by("-created_at")
    serializer_class = OrderSerializer

    @action(detail=True, methods=["get", "post"], url_path="recommend-boxes")
    def recommend_boxes(self, request, pk=None):
        """
        Calculates or recalculates the optimal box recommendation for this order
        using Tier 1 (volumetric & weight) and Tier 2 (3D rotation geometric fit).
        """
        order = self.get_object()
        if request.method == "POST":
            algorithm_version = request.data.get("algorithm_version")
        else:
            algorithm_version = request.query_params.get("algorithm_version")
        
        recommendation = BoxRecommendationService.recommend_for_order(
            order=order,
            algorithm_version=algorithm_version,
        )

        serializer = BoxRecommendationSerializer(recommendation)
        return Response(serializer.data, status=status.HTTP_200_OK)


    @action(detail=True, methods=["post"], url_path="override")
    def submit_override(self, request, pk=None):
        """
        Logs a warehouse packer override when the operator selects an alternative box.
        """
        order = self.get_object()
        if not hasattr(order, "recommendation"):
            return Response(
                {"error": "No recommendation exists for this order yet to override."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        chosen_box_id = request.data.get("chosen_box_id")
        reason = request.data.get("reason", "")

        if not chosen_box_id:
            return Response(
                {"error": "chosen_box_id is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            chosen_box = Box.objects.get(pk=chosen_box_id)
        except Box.DoesNotExist:
            return Response(
                {"error": f"Box with id {chosen_box_id} does not exist."},
                status=status.HTTP_404_NOT_FOUND,
            )

        override = RecommendationOverride.objects.create(
            recommendation=order.recommendation,
            chosen_box=chosen_box,
            reason=reason,
        )

        serializer = RecommendationOverrideSerializer(override)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class BoxRecommendationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = BoxRecommendation.objects.prefetch_related("lines__box", "order").all().order_by("-created_at")
    serializer_class = BoxRecommendationSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["confidence", "algorithm_version"]
    ordering_fields = ["total_cost", "created_at"]

    def get_queryset(self):
        queryset = super().get_queryset()
        confidence = self.request.query_params.get("confidence")
        if confidence:
            queryset = queryset.filter(confidence=confidence)

        requires_manual_pack = self.request.query_params.get("requires_manual_pack")
        if requires_manual_pack is not None:
            queryset = queryset.filter(requires_manual_pack=requires_manual_pack.lower() in ["true", "1"])

        return queryset


class PackingConfigViewSet(viewsets.ModelViewSet):
    queryset = PackingConfig.objects.all().order_by("-updated_at")
    serializer_class = PackingConfigSerializer
