from django.core.management.base import BaseCommand

from shop import catalog
from shop.models import Product


class Command(BaseCommand):
    help = "Load the static catalog into the database (replaces prisma/seed.ts)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--update",
            action="store_true",
            help="Overwrite description, price and image of products that already exist.",
        )

    def handle(self, *args, **options):
        created_count = 0
        updated_count = 0

        for item in catalog.READY_PRODUCTS:
            product = Product.objects.filter(name__iexact=item.name).first()

            if product is None:
                Product.objects.create(
                    name=item.name,
                    description=item.description,
                    price=item.price,
                    image_url=item.image_url,
                    material_id=item.material_id,
                    style_id=item.style_id,
                    base_color_id=item.base_color_id,
                    tags=item.tags,
                )
                created_count += 1
                self.stdout.write(f"  + {item.name}")
                continue

            if not options["update"]:
                self.stdout.write(f"  = {item.name} (exists, skipped)")
                continue

            product.description = item.description
            product.price = item.price
            product.image_url = item.image_url
            product.material_id = item.material_id
            product.style_id = item.style_id
            product.base_color_id = item.base_color_id
            product.tags = item.tags
            product.save()
            updated_count += 1
            self.stdout.write(f"  ~ {item.name} (updated)")

        self.stdout.write(
            self.style.SUCCESS(
                f"Seed complete: {created_count} created, {updated_count} updated."
            )
        )
