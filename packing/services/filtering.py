"""
Tier 1 — volumetric/weight pre-filter.

Cheap SQL-level shortlist of boxes that *could plausibly* hold an order,
based on total volume and total weight alone. This intentionally ignores
shape (that's Tier 2's job) and over-selects rather than under-selects,
via `safety_factor`, since false positives here get caught by Tier 2 while
false negatives would wrongly exclude a box that could have worked.
"""
from decimal import Decimal
from typing import Iterable

from django.db.models import F, QuerySet

from packing.models import Box
from packing.services.config import get_active_config


def candidate_boxes(total_volume_cm3: Decimal, total_weight_kg: Decimal) -> QuerySet:
    """
    Return active boxes whose weight capacity covers the order and whose
    internal volume covers the order's total volume with safety margin,
    cheapest first.
    """
    config = get_active_config()
    safety_factor = config.safety_factor

    required_volume = total_volume_cm3 * safety_factor

    return (
        Box.objects.filter(is_active=True, max_weight_kg__gte=total_weight_kg)
        .annotate(
            internal_volume=F("internal_length_cm") * F("internal_width_cm") * F("internal_height_cm")
        )
        .filter(internal_volume__gte=required_volume)
        .order_by("cost")
    )


def candidate_boxes_for_items(items: Iterable) -> QuerySet:
    """
    Convenience wrapper: takes an iterable of OrderItem (or anything with
    `.product` and `.quantity`) and computes totals before filtering.
    """
    total_volume = Decimal("0")
    total_weight = Decimal("0")
    for item in items:
        total_volume += item.product.volume_cm3 * item.quantity
        total_weight += item.product.weight_kg * item.quantity

    return candidate_boxes(total_volume, total_weight)
