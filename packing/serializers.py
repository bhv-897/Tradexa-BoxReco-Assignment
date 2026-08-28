from decimal import Decimal
from rest_framework import serializers

from packing.models import (
    Box,
    BoxRecommendation,
    Order,
    OrderItem,
    PackingConfig,
    Product,
    RecommendationBoxLine,
    RecommendationOverride,
)


class ProductSerializer(serializers.ModelSerializer):
    volume_cm3 = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    dimensions = serializers.ReadOnlyField()

    class Meta:
        model = Product
        fields = [
            "id",
            "sku",
            "length_cm",
            "width_cm",
            "height_cm",
            "weight_kg",
            "is_fragile",
            "is_stackable",
            "volume_cm3",
            "dimensions",
            "created_at",
            "updated_at",
        ]


class BoxSerializer(serializers.ModelSerializer):
    internal_volume_cm3 = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    internal_dimensions = serializers.ReadOnlyField()

    class Meta:
        model = Box
        fields = [
            "id",
            "name",
            "internal_length_cm",
            "internal_width_cm",
            "internal_height_cm",
            "max_weight_kg",
            "cost",
            "is_active",
            "internal_volume_cm3",
            "internal_dimensions",
            "created_at",
            "updated_at",
        ]


class OrderItemSerializer(serializers.ModelSerializer):
    product_sku = serializers.CharField(source="product.sku", read_only=True)
    product_details = ProductSerializer(source="product", read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(), source="product", write_only=True
    )

    class Meta:
        model = OrderItem
        fields = [
            "id",
            "product_id",
            "product_sku",
            "product_details",
            "quantity",
        ]


class RecommendationBoxLineSerializer(serializers.ModelSerializer):
    box_name = serializers.CharField(source="box.name", read_only=True)
    box_cost = serializers.DecimalField(source="box.cost", max_digits=8, decimal_places=2, read_only=True)
    box_details = BoxSerializer(source="box", read_only=True)

    class Meta:
        model = RecommendationBoxLine
        fields = [
            "id",
            "box",
            "box_name",
            "box_cost",
            "box_details",
            "packed_items",
        ]


class BoxRecommendationSerializer(serializers.ModelSerializer):
    lines = RecommendationBoxLineSerializer(many=True, read_only=True)

    class Meta:
        model = BoxRecommendation
        fields = [
            "id",
            "order",
            "algorithm_version",
            "confidence",
            "total_cost",
            "requires_manual_pack",
            "lines",
            "created_at",
        ]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, required=False)
    total_volume_cm3 = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)
    total_weight_kg = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    recommendation = BoxRecommendationSerializer(read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "created_at",
            "total_volume_cm3",
            "total_weight_kg",
            "items",
            "recommendation",
        ]

    def create(self, validated_data):
        items_data = validated_data.pop("items", [])
        order = Order.objects.create(**validated_data)
        for item_data in items_data:
            OrderItem.objects.create(order=order, **item_data)
        return order


class RecommendationOverrideSerializer(serializers.ModelSerializer):
    chosen_box_name = serializers.CharField(source="chosen_box.name", read_only=True)

    class Meta:
        model = RecommendationOverride
        fields = [
            "id",
            "recommendation",
            "chosen_box",
            "chosen_box_name",
            "reason",
            "created_at",
        ]


class PackingConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = PackingConfig
        fields = [
            "id",
            "name",
            "safety_factor",
            "fit_tolerance_cm",
            "is_active",
            "created_at",
            "updated_at",
        ]
