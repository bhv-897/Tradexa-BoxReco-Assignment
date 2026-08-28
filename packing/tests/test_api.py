from decimal import Decimal
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient
from packing.models import Box, BoxRecommendation, Order, OrderItem, PackingConfig, Product


class ApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()

        PackingConfig.objects.create(
            name="default",
            safety_factor=Decimal("1.30"),
            fit_tolerance_cm=Decimal("0.00"),
            is_active=True,
        )

        self.box = Box.objects.create(
            name="Standard-Box",
            internal_length_cm=Decimal("30.00"),
            internal_width_cm=Decimal("20.00"),
            internal_height_cm=Decimal("15.00"),
            max_weight_kg=Decimal("8.00"),
            cost=Decimal("4.00"),
            is_active=True,
        )

        self.prod = Product.objects.create(
            sku="API-PROD-01",
            length_cm=Decimal("15.00"),
            width_cm=Decimal("10.00"),
            height_cm=Decimal("5.00"),
            weight_kg=Decimal("0.60"),
        )

    def test_list_products_api(self):
        response = self.client.get("/api/products/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

    def test_list_boxes_api(self):
        response = self.client.get("/api/boxes/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

    def test_create_order_api(self):
        payload = {
            "items": [
                {"product_id": self.prod.id, "quantity": 2}
            ]
        }
        response = self.client.post("/api/orders/", data=payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(Order.objects.first().items.count(), 1)

    def test_recommend_boxes_endpoint(self):
        order = Order.objects.create()
        OrderItem.objects.create(order=order, product=self.prod, quantity=1)

        response = self.client.post(f"/api/orders/{order.id}/recommend-boxes/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["confidence"], "high")
        self.assertFalse(response.data["requires_manual_pack"])
        self.assertEqual(float(response.data["total_cost"]), 4.00)
        self.assertEqual(len(response.data["lines"]), 1)
        self.assertEqual(response.data["lines"][0]["box_name"], "Standard-Box")

    def test_override_recommendation_endpoint(self):
        order = Order.objects.create()
        OrderItem.objects.create(order=order, product=self.prod, quantity=1)

        # Generate recommendation first
        self.client.post(f"/api/orders/{order.id}/recommend-boxes/")

        alt_box = Box.objects.create(
            name="Alt-Box",
            internal_length_cm=Decimal("40.00"),
            internal_width_cm=Decimal("30.00"),
            internal_height_cm=Decimal("20.00"),
            max_weight_kg=Decimal("15.00"),
            cost=Decimal("7.00"),
            is_active=True,
        )

        override_payload = {
            "chosen_box_id": alt_box.id,
            "reason": "Fragile items packed with extra bubble wrap"
        }
        response = self.client.post(f"/api/orders/{order.id}/override/", data=override_payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["chosen_box_name"], "Alt-Box")

    def test_product_search_and_filter(self):
        Product.objects.create(
            sku="FRAGILE-GLASS",
            length_cm=Decimal("10.00"),
            width_cm=Decimal("10.00"),
            height_cm=Decimal("10.00"),
            weight_kg=Decimal("1.00"),
            is_fragile=True,
        )

        # Search by SKU
        res = self.client.get("/api/products/?search=FRAGILE")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data), 1)
        self.assertEqual(res.data[0]["sku"], "FRAGILE-GLASS")

        # Filter by is_fragile=true
        res_fragile = self.client.get("/api/products/?is_fragile=true")
        self.assertEqual(res_fragile.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res_fragile.data), 1)

    def test_box_filter_is_active(self):
        Box.objects.create(
            name="Inactive-Box",
            internal_length_cm=Decimal("10.00"),
            internal_width_cm=Decimal("10.00"),
            internal_height_cm=Decimal("10.00"),
            max_weight_kg=Decimal("1.00"),
            cost=Decimal("1.00"),
            is_active=False,
        )

        # Filter by is_active=true
        res_active = self.client.get("/api/boxes/?is_active=true")
        self.assertEqual(res_active.status_code, status.HTTP_200_OK)
        self.assertTrue(all(b["is_active"] for b in res_active.data))

        # Filter by is_active=false
        res_inactive = self.client.get("/api/boxes/?is_active=false")
        self.assertEqual(res_inactive.status_code, status.HTTP_200_OK)
        self.assertTrue(all(not b["is_active"] for b in res_inactive.data))

