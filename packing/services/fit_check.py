"""
Tier 2 — geometric fit check via rotation permutations.

Given the current scope (Tier 1 + Tier 2 only, no true 3D bin packing), this
checks that EVERY item in the order individually fits inside the box in some
rotation. Combined with Tier 1's volume+weight filter, this is a solid
approximation for single-item orders (exact, not approximate) and a
reasonable heuristic for small multi-item orders: it confirms nothing is
individually too oddly-shaped to fit, while Tier 1's safety_factor absorbs
the fact that multiple items won't pack with 100% space efficiency.

This does NOT verify that multiple items simultaneously fit together in 3D
space - that's what Tier 3 (true bin packing) would add later if data shows
it's needed.
"""
from itertools import permutations
from typing import Iterable, Optional, Tuple

from packing.services.config import get_active_config


def fits_in_box(
    item_dims: Tuple[float, float, float],
    box_dims: Tuple[float, float, float],
    tolerance_cm: float = 0.0,
) -> bool:
    """
    Check whether item_dims fits inside box_dims in at least one of the
    (up to) 6 unique rotations.
    """
    box_padded = tuple(d + tolerance_cm for d in box_dims)
    for orientation in set(permutations(item_dims)):
        if all(orientation[i] <= box_padded[i] for i in range(3)):
            return True
    return False


def order_fits_in_box(items: Iterable, box) -> bool:
    """
    Check that every OrderItem's product fits individually in the given box.
    `items` is an iterable of objects with `.product` (having `.dimensions`)
    and `.quantity` (quantity doesn't affect single-item geometric fit, only
    whether the box's volume/weight budget covers all copies - that's
    already handled by Tier 1).
    """
    config = get_active_config()
    tolerance = float(config.fit_tolerance_cm)
    box_dims = box.internal_dimensions

    for item in items:
        if not fits_in_box(item.product.dimensions, box_dims, tolerance_cm=tolerance):
            return False
    return True


def best_fitting_box(items: Iterable, candidate_qs) -> Optional[object]:
    """
    Given Tier 1's candidate queryset (already sorted cheapest-first), return
    the first box where every item individually fits. Returns None if no
    candidate box works.
    """
    items = list(items)  # candidate_qs may be iterated multiple times upstream
    for box in candidate_qs:
        if order_fits_in_box(items, box):
            return box
    return None
