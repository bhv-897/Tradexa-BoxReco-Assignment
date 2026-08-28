from decimal import Decimal
from django.core.management.base import BaseCommand
from packing.models import Order, OrderItem, Product


class Command(BaseCommand):
    help = "Seed edge cases: oversized items, overweight items, tight-fit items, rotated-fit items, etc."

    EDGE_CASE_PRODUCTS = [
        {
            "sku": "EDGE-OVERSIZE-SURFBOARD",
            "length_cm": Decimal("150.00"),
            "width_cm": Decimal("60.00"),
            "height_cm": Decimal("20.00"),
            "weight_kg": Decimal("8.00"),
            "is_fragile": True,
            "is_stackable": False,
        },
        {
            "sku": "EDGE-OVERWEIGHT-ANVIL",
            "length_cm": Decimal("20.00"),
            "width_cm": Decimal("20.00"),
            "height_cm": Decimal("20.00"),
            "weight_kg": Decimal("50.00"),  # max box capacity is 35 kg
            "is_fragile": False,
            "is_stackable": False,
        },
        {
            "sku": "EDGE-TIGHT-FIT-MAILER",
            "length_cm": Decimal("19.95"),
            "width_cm": Decimal("14.95"),
            "height_cm": Decimal("4.95"),
            "weight_kg": Decimal("1.80"),
            "is_fragile": False,
            "is_stackable": True,
        },
        {
            "sku": "EDGE-ROTATED-MAILER",
            # Fits BX-SM-01 (20 x 15 x 5) only when rotated: (4.8, 19.8, 14.8) -> (19.8, 14.8, 4.8)
            "length_cm": Decimal("4.80"),
            "width_cm": Decimal("19.80"),
            "height_cm": Decimal("14.80"),
            "weight_kg": Decimal("1.20"),
            "is_fragile": False,
            "is_stackable": True,
        },
        {
            "sku": "EDGE-BULK-CANDLE",
            "length_cm": Decimal("10.00"),
            "width_cm": Decimal("10.00"),
            "height_cm": Decimal("10.00"),
            "weight_kg": Decimal("0.80"),
            "is_fragile": True,
            "is_stackable": True,
        },
    ]

    EDGE_CASE_ORDERS = [
        {
            "description": "Edge Case 1: Oversized Surfboard (exceeds all box dimensions)",
            "items": [{"sku": "EDGE-OVERSIZE-SURFBOARD", "quantity": 1}],
        },
        {
            "description": "Edge Case 2: Overweight Anvil (exceeds max box weight)",
            "items": [{"sku": "EDGE-OVERWEIGHT-ANVIL", "quantity": 1}],
        },
        {
            "description": "Edge Case 3: Tight-fit product (boundary testing)",
            "items": [{"sku": "EDGE-TIGHT-FIT-MAILER", "quantity": 1}],
        },
        {
            "description": "Edge Case 4: Rotated-fit product (tests 3D orientation matching)",
            "items": [{"sku": "EDGE-ROTATED-MAILER", "quantity": 1}],
        },
        {
            "description": "Edge Case 5: Massive quantity order (100 candles, exceeds all single boxes)",
            "items": [{"sku": "EDGE-BULK-CANDLE", "quantity": 150}],
        },
    ]

    def handle(self, *args, **options):
        # Create products
        for prod_data in self.EDGE_CASE_PRODUCTS:
            Product.objects.update_or_create(
                sku=prod_data["sku"],
                defaults=prod_data,
            )

        # Create orders
        created_orders = 0
        for order_data in self.EDGE_CASE_ORDERS:
            order = Order.objects.create()
            for item_data in order_data["items"]:
                product = Product.objects.get(sku=item_data["sku"])
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=item_data["quantity"],
                )
            created_orders += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully seeded {len(self.EDGE_CASE_PRODUCTS)} edge-case products and {created_orders} edge-case orders."
            )
        )
