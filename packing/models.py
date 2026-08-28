"""
Data model for the box recommendation system.

Design notes:
- Packing logic lives entirely in `packing/services/`, not here. Models only
  expose the raw data + cheap derived properties needed by that logic.
- `internal_volume_cm3` / `volume_cm3` are computed properties, not stored
  columns, at this stage (no precompute layer yet per current scope).
- PackingConfig is a singleton-style model so safety factor / tolerances
  can be tuned in production without a code deploy.
"""
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models


class Product(models.Model):
    sku = models.CharField(max_length=64, unique=True, db_index=True)

    length_cm = models.DecimalField(max_digits=7, decimal_places=2)
    width_cm = models.DecimalField(max_digits=7, decimal_places=2)
    height_cm = models.DecimalField(max_digits=7, decimal_places=2)
    weight_kg = models.DecimalField(max_digits=7, decimal_places=2)

    is_fragile = models.BooleanField(default=False)
    is_stackable = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["weight_kg"]),
        ]

    def __str__(self):
        return self.sku

    @property
    def volume_cm3(self) -> Decimal:
        return self.length_cm * self.width_cm * self.height_cm

    @property
    def dimensions(self) -> tuple:
        """Dimensions as a plain tuple of floats, convenient for geometry checks."""
        return (float(self.length_cm), float(self.width_cm), float(self.height_cm))


class Box(models.Model):
    name = models.CharField(max_length=64, unique=True)

    internal_length_cm = models.DecimalField(max_digits=7, decimal_places=2)
    internal_width_cm = models.DecimalField(max_digits=7, decimal_places=2)
    internal_height_cm = models.DecimalField(max_digits=7, decimal_places=2)
    max_weight_kg = models.DecimalField(max_digits=7, decimal_places=2)
    cost = models.DecimalField(max_digits=8, decimal_places=2)

    is_active = models.BooleanField(default=True, db_index=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["max_weight_kg"]),
            models.Index(fields=["is_active"]),
        ]
        ordering = ["cost"]

    def __str__(self):
        return self.name

    @property
    def internal_volume_cm3(self) -> Decimal:
        return self.internal_length_cm * self.internal_width_cm * self.internal_height_cm

    @property
    def internal_dimensions(self) -> tuple:
        return (
            float(self.internal_length_cm),
            float(self.internal_width_cm),
            float(self.internal_height_cm),
        )


class Order(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.pk}"

    @property
    def total_volume_cm3(self) -> Decimal:
        return sum((i.product.volume_cm3 * i.quantity for i in self.items.all()), Decimal("0"))

    @property
    def total_weight_kg(self) -> Decimal:
        return sum((i.product.weight_kg * i.quantity for i in self.items.all()), Decimal("0"))


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="+")
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.quantity}x {self.product.sku}"

    def clean(self):
        if self.quantity < 1:
            raise ValidationError("quantity must be at least 1")


class PackingConfig(models.Model):
    """
    Singleton-style config row. Use `PackingConfig.get_active()` rather than
    querying this directly, so callers don't need to know about the
    is_active/versioning convention.
    """
    name = models.CharField(max_length=64, default="default")
    is_active = models.BooleanField(default=True)

    # Multiplier applied to an order's total volume before filtering candidate
    # boxes in Tier 1, to account for real packing never being 100% space
    # efficient (gaps, non-cuboid stacking, padding material).
    safety_factor = models.DecimalField(max_digits=4, decimal_places=2, default=Decimal("1.35"))

    # Small tolerance (cm) allowed when comparing a product's rotated
    # dimensions against a box's internal dimensions, to absorb rounding
    # noise in measured product dimensions.
    fit_tolerance_cm = models.DecimalField(max_digits=4, decimal_places=2, default=Decimal("0.00"))

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Packing Config"
        verbose_name_plural = "Packing Config"

    def __str__(self):
        return f"PackingConfig({self.name}, active={self.is_active})"

    @classmethod
    def get_active(cls) -> "PackingConfig":
        config = cls.objects.filter(is_active=True).order_by("-updated_at").first()
        if config is None:
            # Fall back to a sane in-memory default rather than raising,
            # so the recommender never breaks solely because no row exists yet.
            config = cls(name="fallback-default")
        return config


class BoxRecommendation(models.Model):
    class Confidence(models.TextChoices):
        HIGH = "high", "Geometrically verified"
        ESTIMATED = "estimated", "Volume-estimated only"
        NONE = "none", "No fit found - manual pack required"

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="recommendation")
    boxes = models.ManyToManyField(Box, through="RecommendationBoxLine")

    algorithm_version = models.CharField(max_length=32)
    confidence = models.CharField(max_length=16, choices=Confidence.choices)
    total_cost = models.DecimalField(max_digits=9, decimal_places=2)
    requires_manual_pack = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Recommendation for {self.order} ({self.confidence})"


class RecommendationBoxLine(models.Model):
    recommendation = models.ForeignKey(
        BoxRecommendation, on_delete=models.CASCADE, related_name="lines"
    )
    box = models.ForeignKey(Box, on_delete=models.PROTECT, related_name="+")

    # Which order items (and quantities) were assigned to this specific box.
    # Kept as JSON since a multi-box split can assign partial quantities of
    # a given product to different boxes.
    # Shape: [{"order_item_id": 12, "product_sku": "SKU-000123", "quantity": 2}, ...]
    packed_items = models.JSONField()

    def __str__(self):
        return f"{self.box.name} for {self.recommendation}"


class RecommendationOverride(models.Model):
    """
    Logs when warehouse staff reject a system recommendation and pick a
    different box. This is cheap to capture now and is the raw material
    for tuning safety_factor or building an ML ranker later.
    """
    recommendation = models.ForeignKey(
        BoxRecommendation, on_delete=models.CASCADE, related_name="overrides"
    )
    chosen_box = models.ForeignKey(Box, on_delete=models.PROTECT, related_name="+")
    reason = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Override on {self.recommendation} -> {self.chosen_box.name}"
