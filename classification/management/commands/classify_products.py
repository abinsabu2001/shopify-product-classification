import re

from django.core.management.base import BaseCommand

from django.db import transaction

from products.models import Product

from taxonomy.models import ShopifyCategory

from classification.models import ClassificationResult

from classification.image_utils import validate_product_images

class Command(BaseCommand):
    help = "Classify products using Shopify taxonomy"

    # ==============================================================
    # STRONG PRODUCT TYPE RULES
    # ==============================================================

    PRODUCT_TYPE_RULES = {
        # ----------------------------------------------------------
        # SOFAS
        # ----------------------------------------------------------
        "sofa": "Furniture > Sofas",
        "sofas": "Furniture > Sofas",
        "couch": "Furniture > Sofas",
        "couches": "Furniture > Sofas",

        # ----------------------------------------------------------
        # CHAIRS
        # ----------------------------------------------------------
        "armchair": "Furniture > Chairs",
        "arm chairs": "Furniture > Chairs",
        "office chair": "Furniture > Chairs",
        "dining chair": "Furniture > Chairs",
        "side chair": "Furniture > Chairs",
        "accent chair": "Furniture > Chairs",
        "lounge chair": "Furniture > Chairs",
        "bar stool": "Furniture > Chairs",
        "barstool": "Furniture > Chairs",
        "counter stool": "Furniture > Chairs",
        "counter stools": "Furniture > Chairs",
        "stool": "Furniture > Chairs",

        # ----------------------------------------------------------
        # OTTOMANS
        # ----------------------------------------------------------
        "ottoman": "Furniture > Ottomans",

        # ----------------------------------------------------------
        # TABLES
        # ----------------------------------------------------------
        "dining table": "Furniture > Tables",
        "coffee table": "Furniture > Tables",
        "side table": "Furniture > Tables",
        "accent table": "Furniture > Tables",
        "console table": "Furniture > Tables",
        "end table": "Furniture > Tables",
        "dining tables": "Furniture > Tables",
        "table": "Furniture > Tables",
        "tables": "Furniture > Tables",



        # ----------------------------------------------------------
        # TV STANDS
        # ----------------------------------------------------------
        "tv stand": "Furniture > Entertainment Centers & TV Stands",
        "tv stands": "Furniture > Entertainment Centers & TV Stands",
        "television stand": "Furniture > Entertainment Centers & TV Stands",
        "television stands": "Furniture > Entertainment Centers & TV Stands",

        # ----------------------------------------------------------
        # DESKS
        # Actual Shopify path:
        # Furniture > Office Furniture > Desks
        # ----------------------------------------------------------
        "computer desk": "Furniture > Office Furniture > Desks",
        "office desk": "Furniture > Office Furniture > Desks",
        "writing desk": "Furniture > Office Furniture > Desks",
        "executive desk": "Furniture > Office Furniture > Desks",
        "gaming desk": "Furniture > Office Furniture > Desks",
        "desk": "Furniture > Office Furniture > Desks",
        "desks": "Furniture > Office Furniture > Desks",

        # ----------------------------------------------------------
        # BEDS
        # The resolver will find the actual Furniture > ... > Beds
        # category if the exact root path does not exist.
        # ----------------------------------------------------------
        "bed": "__FURNITURE_BEDS__",
        "beds": "__FURNITURE_BEDS__",

        # ----------------------------------------------------------
        # DRESSERS
        # Actual Shopify path:
        # Furniture > Cabinets & Storage > Dressers
        # ----------------------------------------------------------
        "dresser": "Furniture > Cabinets & Storage > Dressers",
        "dressers": "Furniture > Cabinets & Storage > Dressers",

        # ----------------------------------------------------------
        # WARDROBES
        # Actual Shopify path:
        # Furniture > Cabinets & Storage > Armoires & Wardrobes
        # ----------------------------------------------------------
        "wardrobe": "Furniture > Cabinets & Storage > Armoires & Wardrobes",
        "wardrobes": "Furniture > Cabinets & Storage > Armoires & Wardrobes",

        # ----------------------------------------------------------
        # CABINETS
        # ----------------------------------------------------------
        "cabinet": "Furniture > Cabinets & Storage",
        "cabinets": "Furniture > Cabinets & Storage",

        # ----------------------------------------------------------
        # SHELVING
        # ----------------------------------------------------------
        "bookshelf": "Furniture > Shelving",
        "bookshelves": "Furniture > Shelving",
        "shelf": "Furniture > Shelving",
        "shelves": "Furniture > Shelving",

        # ----------------------------------------------------------
        # RUGS
        # ----------------------------------------------------------
        "rug": "Home & Garden > Decor > Rugs",
        "rugs": "Home & Garden > Decor > Rugs",

        # ----------------------------------------------------------
        # CURTAINS
        # ----------------------------------------------------------
        "curtain": "__CURTAIN__",
        "curtains": "__CURTAIN__",

        # ----------------------------------------------------------
        # PENCIL / PEN HOLDERS
        # Actual Shopify path:
        # Office Supplies > Filing & Organization
        # > Desk Organizers > Pen Holders
        # ----------------------------------------------------------
        "pencil holder": (
            "Office Supplies > Filing & Organization > "
            "Desk Organizers > Pen Holders"
        ),
        "pen holder": (
            "Office Supplies > Filing & Organization > "
            "Desk Organizers > Pen Holders"
        ),
        "pencil and pen holder": (
            "Office Supplies > Filing & Organization > "
            "Desk Organizers > Pen Holders"
        ),

        # ----------------------------------------------------------
        # TRASH / WASTE CONTAINERS
        # Actual Shopify path:
        # Home & Garden > Household Supplies > Waste Containment
        # > Trash Cans & Wastebaskets
        # ----------------------------------------------------------
        "trash bin": (
            "Home & Garden > Household Supplies > Waste Containment > "
            "Trash Cans & Wastebaskets"
        ),
        "trash can": (
            "Home & Garden > Household Supplies > Waste Containment > "
            "Trash Cans & Wastebaskets"
        ),
        "waste bin": (
            "Home & Garden > Household Supplies > Waste Containment > "
            "Trash Cans & Wastebaskets"
        ),
        "wastebasket": (
            "Home & Garden > Household Supplies > Waste Containment > "
            "Trash Cans & Wastebaskets"
        ),
        "waste basket": (
            "Home & Garden > Household Supplies > Waste Containment > "
            "Trash Cans & Wastebaskets"
        ),

        # ----------------------------------------------------------
        # LIGHTING
        # ----------------------------------------------------------
        "chandelier": (
            "Home & Garden > Lighting > Lighting Fixtures > Chandeliers"
        ),

        "chandeliers": (
            "Home & Garden > Lighting > Lighting Fixtures > Chandeliers"
        ),

                "pendant light": (
            "Home & Garden > Lighting > Lighting Fixtures > Pendant Light Fixtures"
        ),

        "pendant lights": (
            "Home & Garden > Lighting > Lighting Fixtures > Pendant Light Fixtures"
        ),

        "pendant lighting": (
            "Home & Garden > Lighting > Lighting Fixtures > Pendant Light Fixtures"
        ),

        "ceiling fixture": (
            "Home & Garden > Lighting > Lighting Fixtures > Ceiling Light Fixtures"
        ),

        "ceiling fixtures": (
            "Home & Garden > Lighting > Lighting Fixtures > Ceiling Light Fixtures"
        ),

        "ceiling light": (
            "Home & Garden > Lighting > Lighting Fixtures > Ceiling Light Fixtures"
        ),

        "ceiling lights": (
            "Home & Garden > Lighting > Lighting Fixtures > Ceiling Light Fixtures"
        ),

        # ----------------------------------------------------------
        # BENCHES
        # ----------------------------------------------------------
        "bench": "Furniture > Benches",
        "benches": "Furniture > Benches",

        # ----------------------------------------------------------
        # OUTDOOR FURNITURE SETS
        # ----------------------------------------------------------
        "outdoor patio dining set": (
            "Furniture > Outdoor Furniture > Outdoor Furniture Sets"
        ),

        "outdoor patio dining sets": (
            "Furniture > Outdoor Furniture > Outdoor Furniture Sets"
        ),

        "patio dining set": (
            "Furniture > Outdoor Furniture > Outdoor Furniture Sets"
        ),

        "patio dining sets": (
            "Furniture > Outdoor Furniture > Outdoor Furniture Sets"
        ),

        "outdoor dining set": (
            "Furniture > Outdoor Furniture > Outdoor Furniture Sets"
        ),

        "outdoor dining sets": (
            "Furniture > Outdoor Furniture > Outdoor Furniture Sets"
        ),

        "outdoor patio bar set": (
            "Furniture > Outdoor Furniture > Outdoor Furniture Sets"
        ),

        "outdoor patio bar sets": (
            "Furniture > Outdoor Furniture > Outdoor Furniture Sets"
        ),

        "patio bar set": (
            "Furniture > Outdoor Furniture > Outdoor Furniture Sets"
        ),

        "patio bar sets": (
            "Furniture > Outdoor Furniture > Outdoor Furniture Sets"
        ),

        "outdoor bar set": (
            "Furniture > Outdoor Furniture > Outdoor Furniture Sets"
        ),

        "outdoor bar sets": (
            "Furniture > Outdoor Furniture > Outdoor Furniture Sets"
        ),

        # ----------------------------------------------------------
        # OUTDOOR FURNITURE SETS
        # ----------------------------------------------------------
        "outdoor furniture set": (
            "Furniture > Outdoor Furniture > Outdoor Furniture Sets"
        ),

        "outdoor furniture sets": (
            "Furniture > Outdoor Furniture > Outdoor Furniture Sets"
        ),

        "patio furniture set": (
            "Furniture > Outdoor Furniture > Outdoor Furniture Sets"
        ),

        "patio furniture sets": (
            "Furniture > Outdoor Furniture > Outdoor Furniture Sets"
        ),

                "outdoor pub set": (
            "Furniture > Outdoor Furniture > Outdoor Furniture Sets"
        ),

        "outdoor rattan set": (
            "Furniture > Outdoor Furniture > Outdoor Furniture Sets"
        ),

        # ----------------------------------------------------------
        # DISPLAY STANDS / STORAGE CABINETS
        # ----------------------------------------------------------
        "display stand": (
            "Furniture > Cabinets & Storage > Storage Cabinets & Lockers > Storage Cabinets"
        ),

        "display stands": (
            "Furniture > Cabinets & Storage > Storage Cabinets & Lockers > Storage Cabinets"
        ),


        # ----------------------------------------------------------
        # ENTERTAINMENT CENTERS
        # ----------------------------------------------------------
        "entertainment center": (
            "Furniture > Entertainment Centers & TV Stands"
        ),

        "entertainment centers": (
            "Furniture > Entertainment Centers & TV Stands"
        ),


        # ----------------------------------------------------------
        # BATHROOM VANITIES
        # ----------------------------------------------------------
        "bathroom vanity": (
            "Furniture > Cabinets & Storage > Vanities > Bathroom Vanities"
        ),

        "bathroom vanities": (
            "Furniture > Cabinets & Storage > Vanities > Bathroom Vanities"
        ),

        "wall-mount": (
        "Furniture > Cabinets & Storage > Vanities > Bathroom Vanities"
        ),

        "wall mount": (
        "Furniture > Cabinets & Storage > Vanities > Bathroom Vanities"
        ),

        # ----------------------------------------------------------
        # PENDANT LIGHTS
        # ----------------------------------------------------------
        "pendant": (
            "Home & Garden > Lighting > Lighting Fixtures > Pendant Light Fixtures"
        ),

        "pendant light": (
            "Home & Garden > Lighting > Lighting Fixtures > Pendant Light Fixtures"
        ),

        "pendant lights": (
            "Home & Garden > Lighting > Lighting Fixtures > Pendant Light Fixtures"
        ),

        # ----------------------------------------------------------
        # SIDEBOARDS
        # ----------------------------------------------------------
        "sideboard": (
            "Furniture > Cabinets & Storage > Sideboards"
        ),

        "sideboards": (
            "Furniture > Cabinets & Storage > Sideboards"
        ),

        # ----------------------------------------------------------
        # WALL SCONCES
        # ----------------------------------------------------------
        "wall sconce": (
            "Home & Garden > Lighting > Lighting Fixtures > Wall Light Fixtures"
        ),

        "wall sconces": (
            "Home & Garden > Lighting > Lighting Fixtures > Wall Light Fixtures"
        ),

        # ----------------------------------------------------------
        # BATHROOM SINKS
        # ----------------------------------------------------------
        "bathroom sink": (
            "Hardware > Plumbing > Plumbing Fixtures > Sinks > Bathroom Sinks"
        ),

        "bathroom sinks": (
            "Hardware > Plumbing > Plumbing Fixtures > Sinks > Bathroom Sinks"
        ),

        # ----------------------------------------------------------
        # KITCHEN CARTS
        # ----------------------------------------------------------
        "kitchen cart": (
            "Furniture > Carts & Islands > Carts > Kitchen Carts"
        ),

        "kitchen carts": (
            "Furniture > Carts & Islands > Carts > Kitchen Carts"
        ),


        # ----------------------------------------------------------
        # SERVING / UTILITY CARTS
        # ----------------------------------------------------------
        "dining stand": (
            "Furniture > Carts & Islands > Carts > Utility & Storage Carts"
        ),

        "serving stand": (
            "Furniture > Carts & Islands > Carts > Utility & Storage Carts"
        ),

        "serving stands": (
            "Furniture > Carts & Islands > Carts > Utility & Storage Carts"
        ),

        # ----------------------------------------------------------
        # MIRRORS
        # ----------------------------------------------------------
        "mirror": (
            "Home & Garden > Decor > Mirrors"
        ),

        "mirrors": (
            "Home & Garden > Decor > Mirrors"
        ),

        # ----------------------------------------------------------
        # SWING CHAIRS
        # ----------------------------------------------------------
        "swing chair": (
            "Furniture > Outdoor Furniture > Outdoor Seating > "
            "Outdoor Chairs > Swing Chairs"
        ),

        "swing chairs": (
            "Furniture > Outdoor Furniture > Outdoor Seating > "
            "Outdoor Chairs > Swing Chairs"
        ),

        # ----------------------------------------------------------
        # NIGHTSTANDS
        # ----------------------------------------------------------
        "nightstand": "Furniture > Tables > Nightstands",
        "nightstands": "Furniture > Tables > Nightstands",

        # ----------------------------------------------------------
        # COAT RACKS
        # ----------------------------------------------------------
        "coat rack": (
            "Furniture > Benches > Storage & Entryway Benches > Coat Racks"
        ),

        "coat racks": (
            "Furniture > Benches > Storage & Entryway Benches > Coat Racks"
        ),
    }


    

    # ==============================================================
    # INITIALIZATION
    # ==============================================================

    def handle(self, *args, **options):

        self.stdout.write("Starting product classification...")

        products = Product.objects.all()
        total = products.count()

        self.stdout.write(
            f"Found {total} products."
        )

        # ----------------------------------------------------------
        # Load categories once
        # ----------------------------------------------------------

        self.stdout.write(
            "Loading Shopify categories..."
        )

        categories = list(
            ShopifyCategory.objects.all()
        )

        self.stdout.write(
            f"Loaded {len(categories)} Shopify categories."
        )

        # ----------------------------------------------------------
        # Exact path lookup
        # ----------------------------------------------------------

        self.category_path_lookup = {
            self.normalize_text(category.full_path): category
            for category in categories
        }

        # ----------------------------------------------------------
        # Category name index
        # ----------------------------------------------------------

        self.category_word_index = {}

        for category in categories:

            tokens = self.tokenize(
                category.name
            )

            for token in tokens:

                if len(token) < 3:
                    continue

                self.category_word_index.setdefault(
                    token,
                    set()
                ).add(category.id)

        classified = 0
        manual_review = 0
        failed = 0

        # ----------------------------------------------------------
        # Classify products
        # ----------------------------------------------------------

        for index, product in enumerate(
            products.iterator(),
            start=1
        ):

            try:

                result = self.classify_product(
                    product
                )

                with transaction.atomic():

                    ClassificationResult.objects.update_or_create(
                        product=product,
                        defaults=result,
                    )

                if result["manual_review_required"]:
                    manual_review += 1
                else:
                    classified += 1

            except Exception as exc:

                ClassificationResult.objects.update_or_create(
                    product=product,
                    defaults={
                        "category": None,
                        "confidence_score": 0.0,
                        "alternative_categories": [],
                        "detected_attributes": {},
                        "image_analysis": {},
                        "manual_review_required": True,
                        "approved": False,
                        "status": "failed",
                        "error_message": str(exc),
                    },
                )

                failed += 1

            if index % 100 == 0:

                self.stdout.write(
                    f"Processed {index}/{total} products..."
                )

        self.stdout.write("")

        self.stdout.write(
            self.style.SUCCESS(
                "Product classification completed!"
            )
        )

        self.stdout.write(
            f"Total products: {total}"
        )

        self.stdout.write(
            f"Classified: {classified}"
        )

        self.stdout.write(
            f"Manual review: {manual_review}"
        )

        self.stdout.write(
            f"Failed: {failed}"
        )

    # ==============================================================
    # CLASSIFY PRODUCT
    # ==============================================================

    def classify_product(self, product):

        image_analysis = {
            "total": len(product.images or []),
            "checked": 0,
            "valid": 0,
            "invalid": 0,
            "images": [],
        }



        name_text = self.normalize_text(
            product.product_name
        )


        subcategory_text = self.normalize_text(
            product.product_sub_category
        )

        category_text = self.normalize_text(
            product.product_category
        )

        description_text = self.normalize_text(
            product.product_description
        )

        bullets_text = self.normalize_text(
            product.bullets
        )

        materials_text = self.normalize_text(
            product.materials
        )

        full_text = " ".join(
            [
                name_text,
                subcategory_text,
                category_text,
                description_text,
                bullets_text,
                materials_text,
            ]
        )

        # ----------------------------------------------------------
        # 1. Strong product-type rules
        # ----------------------------------------------------------

        category = self.match_product_type_rule(
            name_text,
            subcategory_text,
        )

        if category:

            detected_attributes = (
                self.detect_attributes(
                    category,
                    full_text,
                )
            )

            return {
                "category": category,
                "confidence_score": 0.95,
                "alternative_categories": [],
                "detected_attributes": detected_attributes,
                "image_analysis": image_analysis,
                "manual_review_required": False,
                "approved": False,
                "status": "completed",
                "error_message": None,
                }

        # ----------------------------------------------------------
        # 2. Category/subcategory fallback
        # ----------------------------------------------------------

        category = self.match_product_category_fields(
            name_text,
            subcategory_text,
            category_text,
        )

        if category:

            detected_attributes = (
                self.detect_attributes(
                    category,
                    full_text,
                )
            )

            return {
                "category": category,
                "confidence_score": 0.85,
                "alternative_categories": [],
                "detected_attributes": detected_attributes,
                "image_analysis": image_analysis,
                "manual_review_required": False,
                "approved": False,
                "status": "completed",
                "error_message": None,
            }

        # ----------------------------------------------------------
        # 3. Taxonomy scoring
        # ----------------------------------------------------------

        candidates = self.find_candidates(
            name_text,
            subcategory_text,
            category_text,
            full_text,
        )

        if not candidates:

            return {
                "category": None,
                "confidence_score": 0.0,
                "alternative_categories": [],
                "detected_attributes": {},
                "image_analysis": image_analysis,
                "manual_review_required": True,
                "approved": False,
                "status": "manual_review",
                "error_message": (
                    "No suitable Shopify category found."
                ),
            }

        scored = []

        for candidate in candidates:

            score = self.score_category(
                candidate,
                name_text,
                subcategory_text,
                category_text,
                full_text,
            )

            scored.append(
                (score, candidate)
            )

        scored.sort(
            key=lambda item: item[0],
            reverse=True,
        )

        best_score, best_category = scored[0]

        # ----------------------------------------------------------
        # Alternatives
        # ----------------------------------------------------------

        alternatives = []

        for score, category in scored[1:6]:

            alternatives.append(
                {
                    "category_id": category.category_id,
                    "category": category.full_path,
                    "score": round(score, 3),
                }
            )

        confidence = min(
            max(best_score, 0.0),
            0.99,
        )

        needs_review = confidence < 0.60

        detected_attributes = {}

        if not needs_review:

            detected_attributes = (
                self.detect_attributes(
                    best_category,
                    full_text,
                )
            )

        return {
            "category": best_category,
            "confidence_score": round(
                confidence,
                3,
            ),
            "alternative_categories": alternatives,
            "detected_attributes": detected_attributes,
            "image_analysis": image_analysis,
            "manual_review_required": needs_review,
            "approved": False,
            "status": (
                "manual_review"
                if needs_review
                else "completed"
            ),
            "error_message": (
                "Low classification confidence."
                if needs_review
                else None
            ),
        }

    # ==============================================================
    # STRONG PRODUCT TYPE MATCH
    # ==============================================================

    def match_product_type_rule(
        self,
        name_text,
        subcategory_text,
    ):

        # Product name has highest priority.
        for phrase, path in self.PRODUCT_TYPE_RULES.items():

            if not self.contains_phrase(
                name_text,
                phrase,
            ):
                continue

            category = self.resolve_special_path(
                path
            )

            if category:
                return category

        # Product subcategory is second priority.
        for phrase, path in self.PRODUCT_TYPE_RULES.items():

            if not self.contains_phrase(
                subcategory_text,
                phrase,
            ):
                continue

            category = self.resolve_special_path(
                path
            )

            if category:
                return category

        return None

    # ==============================================================
    # CATEGORY FIELD MATCHING
    # ==============================================================

    def match_product_category_fields(
        self,
        name_text,
        subcategory_text,
        category_text,
    ):

        combined = " ".join(
            [
                name_text,
                subcategory_text,
                category_text,
            ]
        )

        # Strong contextual combinations.
        contextual_rules = [
            (
                ["bar", "stool"],
                "Furniture > Chairs",
            ),
            (
                ["counter", "stool"],
                "Furniture > Chairs",
            ),
            (
                ["dining", "chair"],
                "Furniture > Chairs",
            ),
            (
                ["office", "chair"],
                "Furniture > Chairs",
            ),
            (
                ["sofa"],
                "Furniture > Sofas",
            ),
            (
                ["couch"],
                "Furniture > Sofas",
            ),
            (
                ["dining", "table"],
                "Furniture > Tables",
            ),
            (
                ["coffee", "table"],
                "Furniture > Tables",
            ),
            (
                ["side", "table"],
                "Furniture > Tables",
            ),
        ]

        for words, path in contextual_rules:

            if all(
                self.contains_word(combined, word)
                for word in words
            ):

                category = self.get_category_by_path(
                    path
                )

                if category:
                    return category

        return None

    # ==============================================================
    # SPECIAL CATEGORY RESOLUTION
    # ==============================================================

    def resolve_special_path(self, path):

        if path == "__FURNITURE_BEDS__":

            return self.find_furniture_category(
                "Beds"
            )

        if path == "__CURTAIN__":

            return self.find_category_containing(
                "curtain",
                preferred_prefix="Home & Garden >"
            )

        return self.get_category_by_path(
            path
        )

    def find_furniture_category(self, name):

        normalized_name = self.normalize_text(
            name
        )

        # Prefer an exact category name under Furniture.
        for category in self.category_path_lookup.values():

            if (
                self.normalize_text(category.name)
                == normalized_name
                and self.normalize_text(
                    category.full_path
                ).startswith("furniture ")
            ):
                return category

        return None

    def find_category_containing(
        self,
        word,
        preferred_prefix=None,
    ):

        word = self.normalize_text(word)

        for category in self.category_path_lookup.values():

            path = self.normalize_text(
                category.full_path
            )

            if preferred_prefix:

                prefix = self.normalize_text(
                    preferred_prefix
                )

                if not path.startswith(prefix):
                    continue

            if word in path:

                return category

        return None

    # ==============================================================
    # FIND CANDIDATES
    # ==============================================================

    def find_candidates(
        self,
        name_text,
        subcategory_text,
        category_text,
        full_text,
    ):

        candidates = {}

        important_text = " ".join(
            [
                name_text,
                subcategory_text,
                category_text,
            ]
        )

        tokens = self.tokenize(
            important_text
        )

        for token in tokens:

            category_ids = (
                self.category_word_index.get(
                    token,
                    set(),
                )
            )

            for category_id in category_ids:

                candidates[category_id] = True

        # Use complete product text only when
        # we have very few candidates.
        if len(candidates) < 5:

            for token in self.tokenize(
                full_text
            ):

                category_ids = (
                    self.category_word_index.get(
                        token,
                        set(),
                    )
                )

                for category_id in category_ids:

                    candidates[category_id] = True

        if not candidates:
            return []

        candidate_ids = list(
            candidates.keys()
        )

        return list(
            ShopifyCategory.objects.filter(
                id__in=candidate_ids
            )
        )

    # ==============================================================
    # CATEGORY SCORING
    # ==============================================================

    def score_category(
        self,
        category,
        name_text,
        subcategory_text,
        category_text,
        full_text,
    ):

        category_name = self.normalize_text(
            category.name
        )

        category_path = self.normalize_text(
            category.full_path
        )

        category_tokens = set(
            self.tokenize(
                category_name
            )
        )

        if not category_tokens:
            return 0.0

        name_tokens = set(
            self.tokenize(
                name_text
            )
        )

        subcategory_tokens = set(
            self.tokenize(
                subcategory_text
            )
        )

        product_category_tokens = set(
            self.tokenize(
                category_text
            )
        )

        full_tokens = set(
            self.tokenize(
                full_text
            )
        )

        name_match = (
            len(
                category_tokens & name_tokens
            )
            / len(category_tokens)
        )

        subcategory_match = (
            len(
                category_tokens
                & subcategory_tokens
            )
            / len(category_tokens)
        )

        product_category_match = (
            len(
                category_tokens
                & product_category_tokens
            )
            / len(category_tokens)
        )

        full_match = (
            len(
                category_tokens & full_tokens
            )
            / len(category_tokens)
        )

        score = (
            (name_match * 0.50)
            + (subcategory_match * 0.30)
            + (product_category_match * 0.10)
            + (full_match * 0.10)
        )

        # Prefer more specific categories.
        depth = category_path.count(">")

        if depth >= 4:
            score += 0.05

        elif depth == 3:
            score += 0.04

        elif depth == 2:
            score += 0.02

        # Exact category-name phrase.
        if self.contains_phrase(
            name_text,
            category_name,
        ):

            score += 0.20

        return min(
            score,
            0.99,
        )

    # ==============================================================
    # ATTRIBUTE DETECTION
    # ==============================================================

    def detect_attributes(
        self,
        category,
        product_text,
    ):

        detected = {}

        attributes = (
            category.attributes.all()
            .prefetch_related("values")
        )

        for attribute in attributes:

            matched_values = []

            for value in attribute.values.all():

                value_text = self.normalize_text(
                    value.value
                )

                if not value_text:
                    continue

                if self.contains_phrase(
                    product_text,
                    value_text,
                ):

                    matched_values.append(
                        {
                            "value_id": value.value_id,
                            "value": value.value,
                        }
                    )

            if matched_values:

                detected[
                    attribute.name
                ] = matched_values

        return detected

    # ==============================================================
    # CATEGORY LOOKUP
    # ==============================================================

    def get_category_by_path(
        self,
        path,
    ):

        normalized = self.normalize_text(
            path
        )

        return self.category_path_lookup.get(
            normalized
        )

    # ==============================================================
    # TEXT HELPERS
    # ==============================================================

    @staticmethod
    def normalize_text(value):

        if not value:
            return ""

        value = str(value)

        # Remove Excel-style line breaks.
        value = value.replace(
            "_x000D_",
            " ",
        )

        value = value.lower()

        # Punctuation -> spaces.
        value = re.sub(
            r"[^a-z0-9]+",
            " ",
            value,
        )

        # Collapse whitespace.
        value = re.sub(
            r"\s+",
            " ",
            value,
        )

        return value.strip()

    @staticmethod
    def tokenize(value):

        if not value:
            return set()

        return set(
            re.findall(
                r"\b[a-z0-9]+\b",
                value.lower(),
            )
        )

    @staticmethod
    def contains_word(
        text,
        word,
    ):

        if not text or not word:
            return False

        pattern = (
            r"\b"
            + re.escape(
                word.lower()
            )
            + r"\b"
        )

        return bool(
            re.search(
                pattern,
                text.lower(),
            )
        )

    @staticmethod
    def contains_phrase(
        text,
        phrase,
    ):
        if not text or not phrase:
            return False

        normalized_text = re.sub(
            r"[^a-z0-9]+",
            " ",
            text.lower(),
        ).strip()

        normalized_phrase = re.sub(
            r"[^a-z0-9]+",
            " ",
            phrase.lower(),
        ).strip()

        phrase_words = normalized_phrase.split()

        if not phrase_words:
            return False

        pattern = (
            r"\b"
            + r"\s+(?:\w+\s+){0,2}".join(
                re.escape(word)
                for word in phrase_words
            )
            + r"\b"
        )

        return bool(
            re.search(
                pattern,
                normalized_text,
            )
        )