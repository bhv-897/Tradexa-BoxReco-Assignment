from django.contrib import admin
from packing.models import (
    Box,
    BoxRecommendation,
    Order,
    OrderItem,
    PackingConfig,
    RecommendationBoxLine,
    RecommendationOverride,
    Product,
)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    autocomplete_fields = ["product"]


class RecommendationBoxLineInline(admin.TabularInline):
    model = RecommendationBoxLine
    extra = 0
    autocomplete_fields = ["box"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "sku",
        "length_cm",
        "width_cm",
        "height_cm",
        "weight_kg",
        "volume_display",
        "is_fragile",
        "is_stackable",
        "updated_at",
    )
    search_fields = ("sku",)
    list_filter = ("is_fragile", "is_stackable")

    @admin.display(description="Volume (cm³)")
    def volume_display(self, obj):
        return f"{obj.volume_cm3:,.2f}"


@admin.register(Box)
class BoxAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "internal_length_cm",
        "internal_width_cm",
        "internal_height_cm",
        "volume_display",
        "max_weight_kg",
        "cost",
        "is_active",
        "updated_at",
    )
    search_fields = ("name",)
    list_filter = ("is_active",)
    ordering = ("cost",)

    @admin.display(description="Internal Volume (cm³)")
    def volume_display(self, obj):
        return f"{obj.internal_volume_cm3:,.2f}"


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "item_count",
        "total_volume_display",
        "total_weight_display",
        "created_at",
    )
    inlines = [OrderItemInline]

    @admin.display(description="Items")
    def item_count(self, obj):
        return obj.items.count()

    @admin.display(description="Total Volume (cm³)")
    def total_volume_display(self, obj):
        return f"{obj.total_volume_cm3:,.2f}"

    @admin.display(description="Total Weight (kg)")
    def total_weight_display(self, obj):
        return f"{obj.total_weight_kg:,.2f}"


@admin.register(PackingConfig)
class PackingConfigAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "safety_factor",
        "fit_tolerance_cm",
        "is_active",
        "updated_at",
    )
    list_filter = ("is_active",)


@admin.register(BoxRecommendation)
class BoxRecommendationAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "order",
        "algorithm_version",
        "confidence",
        "total_cost",
        "requires_manual_pack",
        "created_at",
    )
    list_filter = ("confidence", "requires_manual_pack", "algorithm_version")
    inlines = [RecommendationBoxLineInline]


@admin.register(RecommendationBoxLine)
class RecommendationBoxLineAdmin(admin.ModelAdmin):
    list_display = ("id", "recommendation", "box")
    search_fields = ("box__name",)


@admin.register(RecommendationOverride)
class RecommendationOverrideAdmin(admin.ModelAdmin):
    list_display = ("id", "recommendation", "chosen_box", "reason", "created_at")
    list_filter = ("chosen_box",)
