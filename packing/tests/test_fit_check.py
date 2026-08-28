from decimal import Decimal
from django.test import TestCase
from packing.models import Box, PackingConfig, Product
from packing.services.fit_check import best_fitting_box, fits_in_box, order_fits_in_box


class DummyItem:
    def __init__(self, product, quantity=1):
        self.product = product
        self.quantity = quantity


class FitCheckTests(TestCase):
    def setUp(self):
        PackingConfig.objects.create(
            name="default",
            safety_factor=Decimal("1.35"),
            fit_tolerance_cm=Decimal("0.00"),
            is_active=True,
        )

        self.box = Box.objects.create(
            name="Test-Box-20x15x5",
            internal_length_cm=Decimal("20.00"),
            internal_width_cm=Decimal("15.00"),
            internal_height_cm=Decimal("5.00"),
            max_weight_kg=Decimal("5.00"),
            cost=Decimal("2.50"),
            is_active=True,
        )

    def test_fits_in_box_direct_orientation(self):
        # 18 x 12 x 4 fits directly into 20 x 15 x 5
        self.assertTrue(fits_in_box((18.0, 12.0, 4.0), (20.0, 15.0, 5.0)))

    def test_fits_in_box_rotated_orientation(self):
        # (4.0, 18.0, 12.0) fits into (20.0, 15.0, 5.0) when rotated to (18.0, 12.0, 4.0)
        self.assertTrue(fits_in_box((4.0, 18.0, 12.0), (20.0, 15.0, 5.0)))

    def test_does_not_fit_when_any_dimension_exceeds(self):
        # 22 x 10 x 4 exceeds max dimension 20
        self.assertFalse(fits_in_box((22.0, 10.0, 4.0), (20.0, 15.0, 5.0)))

    def test_order_fits_in_box(self):
        prod1 = Product.objects.create(
            sku="P1",
            length_cm=Decimal("10.00"),
            width_cm=Decimal("5.00"),
            height_cm=Decimal("2.00"),
            weight_kg=Decimal("0.50"),
        )
        prod2 = Product.objects.create(
            sku="P2",
            length_cm=Decimal("4.00"),
            width_cm=Decimal("14.00"),
            height_cm=Decimal("19.00"),  # Fits rotated: (19, 14, 4) <= (20, 15, 5)
            weight_kg=Decimal("0.50"),
        )
        items = [DummyItem(prod1, 1), DummyItem(prod2, 1)]
        self.assertTrue(order_fits_in_box(items, self.box))

    def test_best_fitting_box_selection(self):
        small_box = self.box  # cost 2.50, (20, 15, 5)
        large_box = Box.objects.create(
            name="Large-Box",
            internal_length_cm=Decimal("50.00"),
            internal_width_cm=Decimal("50.00"),
            internal_height_cm=Decimal("50.00"),
            max_weight_kg=Decimal("20.00"),
            cost=Decimal("10.00"),
            is_active=True,
        )
        prod = Product.objects.create(
            sku="P-BIG",
            length_cm=Decimal("25.00"),
            width_cm=Decimal("10.00"),
            height_cm=Decimal("5.00"),
            weight_kg=Decimal("1.00"),
        )
        items = [DummyItem(prod, 1)]
        candidates = [small_box, large_box]
        # P-BIG does not fit in small_box (25 > 20), so large_box should be selected
        best = best_fitting_box(items, candidates)
        self.assertEqual(best, large_box)
