from decimal import Decimal
from django.test import TestCase
from packing.models import Box, BoxRecommendation, Order, OrderItem, PackingConfig, Product
from packing.services.recommender import BoxRecommendationService


class RecommenderTests(TestCase):
    def setUp(self):
        PackingConfig.objects.create(
            name="default",
            safety_factor=Decimal("1.25"),
            fit_tolerance_cm=Decimal("0.00"),
            is_active=True,
        )

        self.small_box = Box.objects.create(
            name="Small-Box",
            internal_length_cm=Decimal("20.00"),
            internal_width_cm=Decimal("15.00"),
            internal_height_cm=Decimal("10.00"),
            max_weight_kg=Decimal("3.00"),
            cost=Decimal("2.00"),
            is_active=True,
        )

        self.large_box = Box.objects.create(
            name="Large-Box",
            internal_length_cm=Decimal("40.00"),
            internal_width_cm=Decimal("30.00"),
            internal_height_cm=Decimal("20.00"),
            max_weight_kg=Decimal("15.00"),
            cost=Decimal("6.00"),
            is_active=True,
        )

        self.book = Product.objects.create(
            sku="BOOK-1",
            length_cm=Decimal("18.00"),
            width_cm=Decimal("12.00"),
            height_cm=Decimal("4.00"),
            weight_kg=Decimal("0.80"),
        )

        self.giant_item = Product.objects.create(
            sku="GIANT-1",
            length_cm=Decimal("100.00"),
            width_cm=Decimal("50.00"),
            height_cm=Decimal("30.00"),
            weight_kg=Decimal("5.00"),
        )

    def test_single_item_recommendation_high_confidence(self):
        order = Order.objects.create()
        OrderItem.objects.create(order=order, product=self.book, quantity=1)

        rec = BoxRecommendationService.recommend_for_order(order)
        self.assertEqual(rec.confidence, BoxRecommendation.Confidence.HIGH)
        self.assertFalse(rec.requires_manual_pack)
        self.assertEqual(rec.total_cost, self.small_box.cost)
        self.assertEqual(rec.lines.count(), 1)
        self.assertEqual(rec.lines.first().box, self.small_box)
        self.assertEqual(rec.lines.first().packed_items[0]["product_sku"], "BOOK-1")

    def test_oversize_item_fallback_to_manual_pack(self):
        order = Order.objects.create()
        OrderItem.objects.create(order=order, product=self.giant_item, quantity=1)

        rec = BoxRecommendationService.recommend_for_order(order)
        self.assertEqual(rec.confidence, BoxRecommendation.Confidence.NONE)
        self.assertTrue(rec.requires_manual_pack)
        self.assertEqual(rec.total_cost, Decimal("0.00"))
        self.assertEqual(rec.lines.count(), 0)

    def test_recommender_idempotency_updates_existing_record(self):
        order = Order.objects.create()
        OrderItem.objects.create(order=order, product=self.book, quantity=1)

        rec1 = BoxRecommendationService.recommend_for_order(order)
        rec2 = BoxRecommendationService.recommend_for_order(order)
        self.assertEqual(rec1.id, rec2.id)
        self.assertEqual(BoxRecommendation.objects.filter(order=order).count(), 1)
