import json
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from taxonomy.models import (
    ShopifyCategory,
    TaxonomyAttribute,
    TaxonomyAttributeValue,
)


class Command(BaseCommand):
    help = "Import Shopify Product Taxonomy into the database"

    def handle(self, *args, **options):

        base_path = (
            Path(__file__).resolve().parents[3]
            / "taxonomy_data"
            / "dist"
            / "en"
        )

        categories_file = base_path / "categories.json"
        attributes_file = base_path / "attributes.json"

        # ---------------------------------------------------------
        # Check files
        # ---------------------------------------------------------

        if not categories_file.exists():
            self.stdout.write(
                self.style.ERROR(
                    f"categories.json not found: {categories_file}"
                )
            )
            return

        if not attributes_file.exists():
            self.stdout.write(
                self.style.ERROR(
                    f"attributes.json not found: {attributes_file}"
                )
            )
            return

        self.stdout.write("Reading Shopify taxonomy...")

        # ---------------------------------------------------------
        # Read categories.json
        # ---------------------------------------------------------

        with open(categories_file, "r", encoding="utf-8") as file:
            category_data = json.load(file)

        verticals = category_data.get("verticals", [])

        self.stdout.write(
            f"Found {len(verticals)} Shopify taxonomy verticals."
        )

        # ---------------------------------------------------------
        # Read attributes.json
        # ---------------------------------------------------------

        self.stdout.write("Reading Shopify attributes...")

        with open(attributes_file, "r", encoding="utf-8") as file:
            attribute_data = json.load(file)

        all_attributes = attribute_data.get("attributes", [])

        self.stdout.write(
            f"Found {len(all_attributes)} Shopify attributes."
        )

        # ---------------------------------------------------------
        # Create attribute lookup
        #
        # Example:
        # gid://shopify/TaxonomyAttribute/5398
        # -> complete attribute information
        # ---------------------------------------------------------

        attribute_lookup = {
            attribute.get("id"): attribute
            for attribute in all_attributes
            if attribute.get("id")
        }

        category_count = 0
        attribute_count = 0
        value_count = 0

        with transaction.atomic():

            # -----------------------------------------------------
            # FIRST PASS
            # Import all categories
            # -----------------------------------------------------

            self.stdout.write("Importing categories...")

            for vertical in verticals:

                categories = vertical.get("categories", [])

                for category in categories:

                    category_count += self.import_category_tree(
                        category
                    )

            # -----------------------------------------------------
            # SECOND PASS
            # Import attributes and values
            # -----------------------------------------------------

            self.stdout.write(
                "Importing attributes and attribute values..."
            )

            for vertical in verticals:

                categories = vertical.get("categories", [])

                for category in categories:

                    attributes, values = self.import_attributes_tree(
                        category,
                        attribute_lookup
                    )

                    attribute_count += attributes
                    value_count += values

        # ---------------------------------------------------------
        # Final result
        # ---------------------------------------------------------

        self.stdout.write("")

        self.stdout.write(
            self.style.SUCCESS(
                "Shopify taxonomy import completed!"
            )
        )

        self.stdout.write(
            f"Categories processed: {category_count}"
        )

        self.stdout.write(
            f"Attributes processed: {attribute_count}"
        )

        self.stdout.write(
            f"Attribute values processed: {value_count}"
        )

    # =============================================================
    # CATEGORY IMPORT
    # =============================================================

    def import_category_tree(
        self,
        category_data,
        parent=None
    ):
        """
        Recursively import Shopify categories
        and their children.
        """

        category_id = category_data.get("id")

        if not category_id:
            return 0

        children = category_data.get(
            "children",
            []
        )

        category, created = (
            ShopifyCategory.objects.update_or_create(
                category_id=category_id,
                defaults={
                    "name": category_data.get(
                        "name",
                        ""
                    ),

                    "full_path": category_data.get(
                        "full_name",
                        category_data.get(
                            "name",
                            ""
                        )
                    ),

                    "parent": parent,

                    "is_leaf": not bool(children),
                },
            )
        )

        count = 1

        for child in children:

            count += self.import_category_tree(
                child,
                parent=category
            )

        return count

    # =============================================================
    # ATTRIBUTE + VALUE IMPORT
    # =============================================================

    def import_attributes_tree(
        self,
        category_data,
        attribute_lookup
    ):
        """
        Recursively import attributes and their values.

        categories.json tells us which attributes belong
        to a category.

        attributes.json contains the complete attribute
        information and its values.
        """

        category_id = category_data.get("id")

        if not category_id:
            return 0, 0

        try:

            category = ShopifyCategory.objects.get(
                category_id=category_id
            )

        except ShopifyCategory.DoesNotExist:

            return 0, 0

        attribute_count = 0
        value_count = 0

        # ---------------------------------------------------------
        # Attributes belonging to this category
        # ---------------------------------------------------------

        category_attributes = category_data.get(
            "attributes",
            []
        )

        for attribute_reference in category_attributes:

            attribute_id = attribute_reference.get("id")

            if not attribute_id:
                continue

            # -----------------------------------------------------
            # Get complete attribute information
            # from attributes.json
            # -----------------------------------------------------

            complete_attribute = attribute_lookup.get(
                attribute_id
            )

            if not complete_attribute:
                self.stdout.write(
                    self.style.WARNING(
                        f"Attribute not found: {attribute_id}"
                    )
                )
                continue

            attribute_name = complete_attribute.get(
                "name",
                ""
            )

            if not attribute_name:
                continue

            handle = complete_attribute.get(
                "handle"
            )

            description = complete_attribute.get(
                "description"
            )

            # -----------------------------------------------------
            # Create / update attribute
            # -----------------------------------------------------

            attribute, created = (
                TaxonomyAttribute.objects.update_or_create(
                    category=category,
                    attribute_id=attribute_id,
                    defaults={
                        "name": attribute_name,
                        "handle": handle,
                        "description": description,
                    },
                )
            )

            attribute_count += 1

            # -----------------------------------------------------
            # Import values from attributes.json
            # -----------------------------------------------------

            values = complete_attribute.get(
                "values",
                []
            )

            for value_data in values:

                value_id = value_data.get(
                    "id"
                )

                value_name = value_data.get(
                    "name"
                )

                value_handle = value_data.get(
                    "handle"
                )

                if not value_id or not value_name:
                    continue

                TaxonomyAttributeValue.objects.update_or_create(
                    attribute=attribute,
                    value_id=value_id,
                    defaults={
                        "value": value_name,
                        "handle": value_handle,
                    },
                )

                value_count += 1

        # ---------------------------------------------------------
        # Recursively process children
        # ---------------------------------------------------------

        for child in category_data.get(
            "children",
            []
        ):

            child_attributes, child_values = (
                self.import_attributes_tree(
                    child,
                    attribute_lookup
                )
            )

            attribute_count += child_attributes
            value_count += child_values

        return attribute_count, value_count