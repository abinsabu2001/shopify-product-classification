from django.db import models
from products.models import Product
from taxonomy.models import ShopifyCategory


class ClassificationResult(models.Model):

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("processing", "Processing"),
        ("completed", "Completed"),
        ("failed", "Failed"),
        ("manual_review", "Manual Review"),
    ]

    product = models.OneToOneField(
        Product,
        on_delete=models.CASCADE,
        related_name="classification"
    )

    category = models.ForeignKey(
        ShopifyCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="classifications"
    )

    confidence_score = models.FloatField(
        null=True,
        blank=True
    )

    alternative_categories = models.JSONField(
        default=list,
        blank=True
    )

    detected_attributes = models.JSONField(
        default=dict,
        blank=True
    )

    image_analysis = models.JSONField(
        default=dict,
        blank=True
    )

    manual_review_required = models.BooleanField(
        default=False
    )

    approved = models.BooleanField(
        default=False
    )

    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default="pending"
    )

    error_message = models.TextField(
        blank=True,
        null=True
    )

    processed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"{self.product.product_name} - Classification"