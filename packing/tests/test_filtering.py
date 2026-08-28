from decimal import Decimal
from django.test import TestCase
from packing.models import Box, PackingConfig, Product
from packing.services.filtering import candidate_boxes, candidate_boxes_for_items


class FilteringTests(TestCase):
    def setUp(self):
        # Create test config with safety factor 1.20
        PackingConfig.objects.create(
            name="test-config",
            safety_factor=Decimal("1.20"),
            fit_tolerance_cm=Decimal("0.00"),
            is_active=True,
        )

        # Box A: Vol = 1000 cm3 (10x10x10), Max weight = 5kg, Cost = $2.00
        self.box_a = Box.objects.create(
            name="Box-A",
            internal_length_cm=Decimal("10.00"),
            internal_width_cm=Decimal("10.00"),
            internal_height_cm=Decimal("10.00"),
            max_weight_kg=Decimal("5.00"),
            cost=Decimal("2.00"),
            is_active=True,
        )

        # Box B: Vol = 8000 cm3 (20x20x20), Max weight = 10kg, Cost = $5.00
        self.box_b = Box.objects.create(
            name="Box-B",
            internal_length_cm=Decimal("20.00"),
            internal_width_cm=Decimal("20.00"),
            internal_height_cm=Decimal("20.00"),
            max_weight_kg=Decimal("10.00"),
            cost=Decimal("5.00"),
            is_active=True,
        )

        # Box C: Inactive Box
        self.box_c = Box.objects.create(
            name="Box-C-Inactive",
            internal_length_cm=Decimal("30.00"),
            internal_width_cm=Decimal("30.00"),
            internal_height_cm=Decimal("30.00"),
            max_weight_kg=Decimal("20.00"),
            cost=Decimal("1.00"),
            is_active=False,
        )

    def test_filter_candidate_boxes_by_volume_and_weight(self):
        # Total volume 500 cm3 * 1.20 = 600 cm3. Weight = 3kg.
        # Both Box A (1000 cm3, 5kg) and Box B (8000 cm3, 10kg) qualify.
        # Sorted cheapest first: [Box A, Box B]
        candidates = list(candidate_boxes(Decimal("500.00"), Decimal("3.00")))
        self.assertEqual(candidates, [self.box_a, self.box_b])

    def test_filter_excludes_box_when_weight_exceeded(self):
        # Weight = 6kg. Box A only holds 5kg, so only Box B qualifies.
        candidates = list(candidate_boxes(Decimal("500.00"), Decimal("6.00")))
        self.assertEqual(candidates, [self.box_b])

    def test_filter_excludes_box_when_volume_with_safety_factor_exceeded(self):
        # Total volume 900 cm3 * 1.20 = 1080 cm3. Box A only has 1000 cm3, so only Box B qualifies.
        candidates = list(candidate_boxes(Decimal("900.00"), Decimal("3.00")))
        self.assertEqual(candidates, [self.box_b])

    def test_filter_excludes_inactive_boxes(self):
        # Inactive Box C is cheapest ($1.00) and largest, but is_active=False, so it must not be included.
        candidates = list(candidate_boxes(Decimal("100.00"), Decimal("1.00")))
        self.assertNotIn(self.box_c, candidates)
