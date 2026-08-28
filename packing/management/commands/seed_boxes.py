from decimal import Decimal
from django.core.management.base import BaseCommand
from packing.models import Box, PackingConfig


class Command(BaseCommand):
    help = "Seed standard packaging boxes and default packing configuration"

    BOXES = [
        {
            "name": "Small Mailer (BX-SM-01)",
            "internal_length_cm": Decimal("20.00"),
            "internal_width_cm": Decimal("15.00"),
            "internal_height_cm": Decimal("5.00"),
            "max_weight_kg": Decimal("2.00"),
            "cost": Decimal("1.50"),
            "is_active": True,
        },
        {
            "name": "Small Cube (BX-SM-02)",
            "internal_length_cm": Decimal("15.00"),
            "internal_width_cm": Decimal("15.00"),
            "internal_height_cm": Decimal("15.00"),
            "max_weight_kg": Decimal("3.00"),
            "cost": Decimal("2.00"),
            "is_active": True,
        },
        {
            "name": "Medium Standard (BX-MD-01)",
            "internal_length_cm": Decimal("30.00"),
            "internal_width_cm": Decimal("20.00"),
            "internal_height_cm": Decimal("15.00"),
            "max_weight_kg": Decimal("7.00"),
            "cost": Decimal("3.50"),
            "is_active": True,
        },
        {
            "name": "Medium Deep (BX-MD-02)",
            "internal_length_cm": Decimal("30.00"),
            "internal_width_cm": Decimal("30.00"),
            "internal_height_cm": Decimal("25.00"),
            "max_weight_kg": Decimal("10.00"),
            "cost": Decimal("5.00"),
            "is_active": True,
        },
        {
            "name": "Large Flat (BX-LG-01)",
            "internal_length_cm": Decimal("45.00"),
            "internal_width_cm": Decimal("35.00"),
            "internal_height_cm": Decimal("15.00"),
            "max_weight_kg": Decimal("12.00"),
            "cost": Decimal("6.50"),
            "is_active": True,
        },
        {
            "name": "Large Standard (BX-LG-02)",
            "internal_length_cm": Decimal("50.00"),
            "internal_width_cm": Decimal("40.00"),
            "internal_height_cm": Decimal("30.00"),
            "max_weight_kg": Decimal("20.00"),
            "cost": Decimal("8.50"),
            "is_active": True,
        },
        {
            "name": "Extra Large (BX-XL-01)",
            "internal_length_cm": Decimal("60.00"),
            "internal_width_cm": Decimal("50.00"),
            "internal_height_cm": Decimal("40.00"),
            "max_weight_kg": Decimal("30.00"),
            "cost": Decimal("12.00"),
            "is_active": True,
        },
        {
            "name": "Tube Long Box (BX-TB-01)",
            "internal_length_cm": Decimal("80.00"),
            "internal_width_cm": Decimal("12.00"),
            "internal_height_cm": Decimal("12.00"),
            "max_weight_kg": Decimal("5.00"),
            "cost": Decimal("4.00"),
            "is_active": True,
        },
        {
            "name": "Heavy Duty Compact (BX-HD-01)",
            "internal_length_cm": Decimal("25.00"),
            "internal_width_cm": Decimal("25.00"),
            "internal_height_cm": Decimal("25.00"),
            "max_weight_kg": Decimal("35.00"),
            "cost": Decimal("7.00"),
            "is_active": True,
        },
        {
            "name": "Inactive Discontinued (BX-DISC-01)",
            "internal_length_cm": Decimal("28.00"),
            "internal_width_cm": Decimal("18.00"),
            "internal_height_cm": Decimal("12.00"),
            "max_weight_kg": Decimal("6.00"),
            "cost": Decimal("1.00"),
            "is_active": False,
        },
    ]

    def handle(self, *args, **options):
        # Ensure default PackingConfig exists
        config, created = PackingConfig.objects.get_or_create(
            name="default",
            defaults={
                "safety_factor": Decimal("1.35"),
                "fit_tolerance_cm": Decimal("0.00"),
                "is_active": True,
            },
        )
        if created:
            self.stdout.write(self.style.SUCCESS("Created default PackingConfig"))

        created_count = 0
        updated_count = 0
        for box_data in self.BOXES:
            box, created = Box.objects.update_or_create(
                name=box_data["name"],
                defaults=box_data,
            )
            if created:
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully seeded boxes: {created_count} created, {updated_count} updated."
            )
        )
