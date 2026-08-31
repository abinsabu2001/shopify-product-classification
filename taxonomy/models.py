from django.db import models


class ShopifyCategory(models.Model):
    category_id = models.CharField(
        max_length=255,
        unique=True
    )

    name = models.CharField(
        max_length=500
    )

    full_path = models.TextField()

    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="children"
    )

    is_leaf = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.full_path


class TaxonomyAttribute(models.Model):
    attribute_id = models.CharField(
        max_length=255,
        null=True,
        blank=True
    )

    name = models.CharField(
        max_length=255
    )

    handle = models.CharField(
        max_length=500,
        blank=True,
        null=True
    )

    description = models.TextField(
        blank=True,
        null=True
    )

    category = models.ForeignKey(
        ShopifyCategory,
        on_delete=models.CASCADE,
        related_name="attributes"
    )

    def __str__(self):
        return f"{self.category.name} - {self.name}"


class TaxonomyAttributeValue(models.Model):
    value_id = models.CharField(
        max_length=255,
        null=True,
        blank=True
    )

    attribute = models.ForeignKey(
        TaxonomyAttribute,
        on_delete=models.CASCADE,
        related_name="values"
    )

    value = models.CharField(
        max_length=255
    )

    handle = models.CharField(
        max_length=500,
        blank=True,
        null=True
    )

    def __str__(self):
        return self.value