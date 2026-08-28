from decimal import Decimal
from django.core.management.base import BaseCommand
from packing.models import Product


class Command(BaseCommand):
    help = "Seed realistic e-commerce product catalog with various shapes, weights, and characteristics"

    PRODUCTS = [
        {
            "sku": "SKU-BOOK-001",
            "length_cm": Decimal("22.00"),
            "width_cm": Decimal("15.00"),
            "height_cm": Decimal("3.00"),
            "weight_kg": Decimal("0.45"),
            "is_fragile": False,
            "is_stackable": True,
        },
        {
            "sku": "SKU-LAPTOP-002",
            "length_cm": Decimal("36.00"),
            "width_cm": Decimal("25.00"),
            "height_cm": Decimal("2.50"),
            "weight_kg": Decimal("2.10"),
            "is_fragile": True,
            "is_stackable": False,
        },
        {
            "sku": "SKU-MUG-003",
            "length_cm": Decimal("12.00"),
            "width_cm": Decimal("10.00"),
            "height_cm": Decimal("11.00"),
            "weight_kg": Decimal("0.35"),
            "is_fragile": True,
            "is_stackable": False,
        },
        {
            "sku": "SKU-SHOE-004",
            "length_cm": Decimal("32.00"),
            "width_cm": Decimal("20.00"),
            "height_cm": Decimal("12.00"),
            "weight_kg": Decimal("1.20"),
            "is_fragile": False,
            "is_stackable": True,
        },
        {
            "sku": "SKU-SHIRT-005",
            "length_cm": Decimal("25.00"),
            "width_cm": Decimal("20.00"),
            "height_cm": Decimal("4.00"),
            "weight_kg": Decimal("0.25"),
            "is_fragile": False,
            "is_stackable": True,
        },
        {
            "sku": "SKU-POSTER-006",
            "length_cm": Decimal("75.00"),
            "width_cm": Decimal("8.00"),
            "height_cm": Decimal("8.00"),
            "weight_kg": Decimal("0.30"),
            "is_fragile": False,
            "is_stackable": True,
        },
        {
            "sku": "SKU-KETTLEBELL-007",
            "length_cm": Decimal("20.00"),
            "width_cm": Decimal("20.00"),
            "height_cm": Decimal("24.00"),
            "weight_kg": Decimal("16.00"),
            "is_fragile": False,
            "is_stackable": False,
        },
        {
            "sku": "SKU-MONITOR-008",
            "length_cm": Decimal("58.00"),
            "width_cm": Decimal("42.00"),
            "height_cm": Decimal("14.00"),
            "weight_kg": Decimal("6.50"),
            "is_fragile": True,
            "is_stackable": False,
        },
        {
            "sku": "SKU-HEADPHONES-009",
            "length_cm": Decimal("18.00"),
            "width_cm": Decimal("15.00"),
            "height_cm": Decimal("8.00"),
            "weight_kg": Decimal("0.40"),
            "is_fragile": True,
            "is_stackable": True,
        },
        {
            "sku": "SKU-BOTTLE-010",
            "length_cm": Decimal("26.00"),
            "width_cm": Decimal("8.00"),
            "height_cm": Decimal("8.00"),
            "weight_kg": Decimal("0.85"),
            "is_fragile": True,
            "is_stackable": False,
        },
    ]

    def handle(self, *args, **options):
        created_count = 0
        updated_count = 0
        for prod_data in self.PRODUCTS:
            prod, created = Product.objects.update_or_create(
                sku=prod_data["sku"],
                defaults=prod_data,
            )
            if created:
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully seeded products: {created_count} created, {updated_count} updated."
            )
        )
