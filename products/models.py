from django.db import models


class Product(models.Model):
    product_number = models.CharField(max_length=100, unique=True)
    model_number = models.CharField(max_length=100, blank=True, null=True)

    product_category = models.CharField(max_length=255, blank=True, null=True)
    product_sub_category = models.CharField(max_length=255, blank=True, null=True)

    collection_name = models.CharField(max_length=255, blank=True, null=True)
    color_collection = models.CharField(max_length=255, blank=True, null=True)
    product_color = models.CharField(max_length=255, blank=True, null=True)

    product_name = models.CharField(max_length=500)
    product_description = models.TextField(blank=True, null=True)
    bullets = models.TextField(blank=True, null=True)
    set_includes = models.TextField(blank=True, null=True)

    product_weight = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True
    )

    materials = models.TextField(blank=True, null=True)
    product_dimensions = models.TextField(blank=True, null=True)

    assembly_required = models.CharField(max_length=20, blank=True, null=True)
    is_set = models.CharField(max_length=20, blank=True, null=True)
    stackable = models.CharField(max_length=20, blank=True, null=True)

    country_of_origin = models.CharField(max_length=100, blank=True, null=True)

    item_cost = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        blank=True,
        null=True
    )

    map_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        blank=True,
        null=True
    )

    msrp = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        blank=True,
        null=True
    )

    images = models.JSONField(default=list, blank=True)

    shipping_method = models.CharField(max_length=100, blank=True, null=True)
    total_box_count = models.IntegerField(blank=True, null=True)
    pallet_count = models.IntegerField(blank=True, null=True)

    shipping_weight = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True
    )

    total_cbm = models.DecimalField(
        max_digits=10,
        decimal_places=3,
        blank=True,
        null=True
    )

    package_dimensions = models.TextField(blank=True, null=True)
    product_url = models.URLField(max_length=1000, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.product_name