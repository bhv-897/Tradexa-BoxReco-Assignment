from django.core.management.base import BaseCommand
from packing.models import Order, OrderItem, Product


class Command(BaseCommand):
    help = "Seed representative single-item and multi-item customer orders"

    ORDERS = [
        {
            "description": "Order 1: Single Book (small flat)",
            "items": [
                {"sku": "SKU-BOOK-001", "quantity": 1},
            ],
        },
        {
            "description": "Order 2: Single Laptop (thin large)",
            "items": [
                {"sku": "SKU-LAPTOP-002", "quantity": 1},
            ],
        },
        {
            "description": "Order 3: Single Poster Tube (long narrow)",
            "items": [
                {"sku": "SKU-POSTER-006", "quantity": 1},
            ],
        },
        {
            "description": "Order 4: Single Heavy Kettlebell (dense & compact)",
            "items": [
                {"sku": "SKU-KETTLEBELL-007", "quantity": 1},
            ],
        },
        {
            "description": "Order 5: Multi-item Apparel & Book (2 Shirts + 1 Book)",
            "items": [
                {"sku": "SKU-SHIRT-005", "quantity": 2},
                {"sku": "SKU-BOOK-001", "quantity": 1},
            ],
        },
        {
            "description": "Order 6: Tech Bundle (1 Laptop + 1 Headphones)",
            "items": [
                {"sku": "SKU-LAPTOP-002", "quantity": 1},
                {"sku": "SKU-HEADPHONES-009", "quantity": 1},
            ],
        },
        {
            "description": "Order 7: Drinkware Multi-pack (4 Mugs)",
            "items": [
                {"sku": "SKU-MUG-003", "quantity": 4},
            ],
        },
        {
            "description": "Order 8: Large Gaming Monitor (large bulky single)",
            "items": [
                {"sku": "SKU-MONITOR-008", "quantity": 1},
            ],
        },
    ]

    def handle(self, *args, **options):
        # We ensure products exist first
        created_count = 0
        for order_data in self.ORDERS:
            order = Order.objects.create()
            for item_data in order_data["items"]:
                product = Product.objects.get(sku=item_data["sku"])
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=item_data["quantity"],
                )
            created_count += 1

        self.stdout.write(
            self.style.SUCCESS(f"Successfully seeded {created_count} orders with items.")
        )
