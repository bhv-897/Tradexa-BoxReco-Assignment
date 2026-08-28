"""
Orchestrator service for Box Recommendation.

Coordinates Tier 1 (SQL-based volumetric and weight pre-filter) and
Tier 2 (permutation rotation geometric fit check), creates/updates
BoxRecommendation and RecommendationBoxLine database records, and
gracefully handles edge cases and manual-pack fallbacks.
"""
from decimal import Decimal
from typing import Optional, Union

from django.db import transaction

from packing.models import BoxRecommendation, Order, RecommendationBoxLine
from packing.services.filtering import candidate_boxes_for_items
from packing.services.fit_check import best_fitting_box


class BoxRecommendationService:
    ALGORITHM_VERSION = "tier1_tier2_v1"

    @classmethod
    def recommend_for_order(
        cls,
        order: Union[Order, int],
        algorithm_version: Optional[str] = None,
    ) -> BoxRecommendation:
        """
        Generate or update a BoxRecommendation for the given order.
        """
        if isinstance(order, Order):
            order_instance = order
        else:
            order_instance = Order.objects.get(pk=order)

        version = algorithm_version or cls.ALGORITHM_VERSION
        items = list(order_instance.items.select_related("product").all())

        if not items:
            # Empty order cannot be packaged
            with transaction.atomic():
                rec, _ = BoxRecommendation.objects.update_or_create(
                    order=order_instance,
                    defaults={
                        "algorithm_version": version,
                        "confidence": BoxRecommendation.Confidence.NONE,
                        "total_cost": Decimal("0.00"),
                        "requires_manual_pack": True,
                    },
                )
                rec.lines.all().delete()
                return rec


        # Tier 1: Candidate boxes by volume & weight
        candidates = candidate_boxes_for_items(items)

        # Tier 2: Geometric fit check
        best_box = best_fitting_box(items, candidates)

        with transaction.atomic():
            if best_box is not None:
                # Successfully found a single fitting box
                rec, _ = BoxRecommendation.objects.update_or_create(
                    order=order_instance,
                    defaults={
                        "algorithm_version": version,
                        "confidence": BoxRecommendation.Confidence.HIGH,
                        "total_cost": best_box.cost,
                        "requires_manual_pack": False,
                    },
                )
                rec.lines.all().delete()

                packed_items_payload = [
                    {
                        "order_item_id": item.id,
                        "product_sku": item.product.sku,
                        "quantity": item.quantity,
                    }
                    for item in items
                ]

                RecommendationBoxLine.objects.create(
                    recommendation=rec,
                    box=best_box,
                    packed_items=packed_items_payload,
                )
            else:
                # No candidate box fit the geometry or volume/weight capacity
                rec, _ = BoxRecommendation.objects.update_or_create(
                    order=order_instance,
                    defaults={
                        "algorithm_version": version,
                        "confidence": BoxRecommendation.Confidence.NONE,
                        "total_cost": Decimal("0.00"),
                        "requires_manual_pack": True,
                    },
                )
                rec.lines.all().delete()

        return rec
