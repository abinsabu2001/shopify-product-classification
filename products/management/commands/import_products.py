import os

import pandas as pd
from django.core.management.base import BaseCommand
from django.db import transaction

from products.models import Product


class Command(BaseCommand):
    help = "Import products from the Product List Excel file"

    def handle(self, *args, **options):

        file_path = os.path.join(
            "data",
            "Product List.xlsx"
        )

        if not os.path.exists(file_path):
            self.stdout.write(
                self.style.ERROR(
                    f"Excel file not found: {file_path}"
                )
            )
            return

        self.stdout.write("Reading Excel file...")

        try:
            df = pd.read_excel(file_path)
        except Exception as exc:
            self.stdout.write(
                self.style.ERROR(
                    f"Could not read Excel file: {exc}"
                )
            )
            return

        # Remove accidental spaces from Excel column names
        df.columns = df.columns.str.strip()

        self.stdout.write(
            self.style.SUCCESS(
                f"Found {len(df)} products in the Excel file."
            )
        )

        imported = 0
        skipped = 0

        for index, row in df.iterrows():

            try:
                product_number = self.clean_value(
                    row.get("Product Number")
                )

                product_name = self.clean_value(
                    row.get("Product Name")
                )

                # Required fields
                if not product_number or not product_name:
                    skipped += 1

                    self.stdout.write(
                        self.style.WARNING(
                            f"Skipping row {index + 2}: "
                            "missing product number or product name."
                        )
                    )

                    continue

                # Collect available image URLs
                images = []

                for i in range(1, 21):

                    image = self.clean_value(
                        row.get(f"Image {i}")
                    )

                    if image:
                        images.append(image)

                product_data = {
                    "model_number": self.clean_value(
                        row.get("Model Number")
                    ),

                    "product_category": self.clean_value(
                        row.get("Product Category")
                    ),

                    "product_sub_category": self.clean_value(
                        row.get("Product Sub Category")
                    ),

                    "collection_name": self.clean_value(
                        row.get("Collection Name")
                    ),

                    "color_collection": self.clean_value(
                        row.get("Color Collection")
                    ),

                    "product_color": self.clean_value(
                        row.get("Product Color")
                    ),

                    "product_description": self.clean_value(
                        row.get("Product Description")
                    ),

                    "bullets": self.clean_value(
                        row.get("Bullets")
                    ),

                    "set_includes": self.clean_value(
                        row.get("Set Includes")
                    ),

                    "materials": self.clean_value(
                        row.get("Materials")
                    ),

                    "product_dimensions": self.clean_value(
                        row.get("Product Dimensions")
                    ),

                    "assembly_required": self.clean_value(
                        row.get("Assembly Required")
                    ),

                    "is_set": self.clean_value(
                        row.get("Is a Set")
                    ),

                    "stackable": self.clean_value(
                        row.get("Stackable")
                    ),

                    "country_of_origin": self.clean_value(
                        row.get("Country Of Origin")
                    ),

                    "images": images,

                    "shipping_method": self.clean_value(
                        row.get("Shipping Method")
                    ),

                    "package_dimensions": self.clean_value(
                        row.get("Package Dimensions")
                    ),

                    "product_url": self.clean_value(
                        row.get("Product URL")
                    ),
                }

                # Numeric fields
                product_data["product_weight"] = self.clean_number(
                    row.get("Product Weight")
                )

                product_data["item_cost"] = self.clean_number(
                    row.get("Item Cost")
                )

                product_data["map_price"] = self.clean_number(
                    row.get("MAP")
                )

                product_data["msrp"] = self.clean_number(
                    row.get("MSRP")
                )

                product_data["shipping_weight"] = self.clean_number(
                    row.get("Shipping Weight")
                )

                product_data["total_cbm"] = self.clean_number(
                    row.get("Total CBM")
                )

                product_data["total_box_count"] = self.clean_integer(
                    row.get("Total Box Count")
                )

                product_data["pallet_count"] = self.clean_integer(
                    row.get("Pallet Count")
                )

                # Save one product at a time.
                # If one product fails, the remaining products continue.
                with transaction.atomic():

                    Product.objects.update_or_create(
                        product_number=product_number,
                        defaults={
                            "product_name": product_name,
                            **product_data,
                        },
                    )

                imported += 1

            except Exception as exc:

                skipped += 1

                self.stdout.write(
                    self.style.ERROR(
                        f"Error processing row {index + 2}: {exc}"
                    )
                )

        self.stdout.write("")

        self.stdout.write(
            self.style.SUCCESS(
                f"Import completed. Imported/updated: {imported}"
            )
        )

        self.stdout.write(
            self.style.WARNING(
                f"Skipped/failed: {skipped}"
            )
        )

    @staticmethod
    def clean_value(value):

        if pd.isna(value):
            return None

        value = str(value).strip()

        if not value:
            return None

        return value

    @staticmethod
    def clean_number(value):

        if pd.isna(value):
            return None

        try:
            return float(value)

        except (ValueError, TypeError):
            return None

    @staticmethod
    def clean_integer(value):

        if pd.isna(value):
            return None

        try:
            return int(float(value))

        except (ValueError, TypeError):
            return None