from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from products.models import Product


# ============================================================
# Dashboard
# ============================================================

@ensure_csrf_cookie
def dashboard(request):
    return render(
        request,
        "products/dashboard.html"
    )


# ============================================================
# Product List API
# ============================================================

def product_list(request):

    products = Product.objects.all().order_by("id")

    data = []

    for product in products:

        classification = getattr(
            product,
            "classification",
            None
        )

        data.append({

            "product_number": product.product_number,

            "product_name": product.product_name,

            "product_category": product.product_category,

            "product_sub_category": product.product_sub_category,

            "images": product.images,

            "classification": {

                "category": (
                    classification.category.full_path
                    if classification
                    and classification.category
                    else None
                ),

                "confidence_score": (
                    classification.confidence_score
                    if classification
                    else None
                ),

                "manual_review_required": (
                    classification.manual_review_required
                    if classification
                    else False
                ),

                "approved": (
                    classification.approved
                    if classification
                    else False
                ),

                "status": (
                    classification.status
                    if classification
                    else None
                ),

                "detected_attributes": (
                    classification.detected_attributes
                    if classification
                    else {}
                ),

                "image_analysis": (
                    classification.image_analysis
                    if classification
                    else {}
                ),
            },
        })

    return JsonResponse({
        "count": len(data),
        "products": data,
    })


# ============================================================
# Product Detail API
# ============================================================

def product_detail(request, product_number):

    try:

        product = Product.objects.get(
            product_number=product_number
        )

    except Product.DoesNotExist:

        return JsonResponse(
            {
                "error": "Product not found"
            },
            status=404
        )

    classification = getattr(
        product,
        "classification",
        None
    )

    data = {

        "product_number": product.product_number,

        "product_name": product.product_name,

        "product_category": product.product_category,

        "product_sub_category": product.product_sub_category,

        "description": product.product_description,

        "bullets": product.bullets,

        "materials": product.materials,

        "images": product.images,

        "classification": {

            "category": (
                classification.category.full_path
                if classification
                and classification.category
                else None
            ),

            "confidence_score": (
                classification.confidence_score
                if classification
                else None
            ),

            "manual_review_required": (
                classification.manual_review_required
                if classification
                else False
            ),

            "approved": (
                classification.approved
                if classification
                else False
            ),

            "status": (
                classification.status
                if classification
                else None
            ),

            "detected_attributes": (
                classification.detected_attributes
                if classification
                else {}
            ),

            "image_analysis": (
                classification.image_analysis
                if classification
                else {}
            ),
        },
    }

    return JsonResponse(data)


# ============================================================
# Approve Classification API
# ============================================================

@require_POST
def approve_classification(request, product_number):

    try:

        product = Product.objects.get(
            product_number=product_number
        )

    except Product.DoesNotExist:

        return JsonResponse(
            {
                "error": "Product not found"
            },
            status=404
        )

    classification = getattr(
        product,
        "classification",
        None
    )

    if classification is None:

        return JsonResponse(
            {
                "error": "Classification not found"
            },
            status=404
        )

    # --------------------------------------------------------
    # Approve classification
    # --------------------------------------------------------

    classification.approved = True

    classification.manual_review_required = False

    classification.status = "completed"

    classification.save(
        update_fields=[
            "approved",
            "manual_review_required",
            "status",
            "updated_at",
        ]
    )

    # --------------------------------------------------------
    # Return success response
    # --------------------------------------------------------

    return JsonResponse({

        "success": True,

        "message": "Classification approved successfully.",

        "product_number": product.product_number,

        "category": (
            classification.category.full_path
            if classification.category
            else None
        ),

        "approved": classification.approved,

        "status": classification.status,
    })