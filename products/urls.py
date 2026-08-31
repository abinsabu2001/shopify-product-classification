from django.urls import path

from .views import (
    dashboard,
    product_list,
    product_detail,
    approve_classification,
)


urlpatterns = [
    path("", dashboard, name="dashboard"),

    path(
        "api/",
        product_list,
        name="product-list",
    ),

    path(
        "api/<str:product_number>/",
        product_detail,
        name="product-detail",
    ),

    path(
        "api/<str:product_number>/approve/",
        approve_classification,
        name="approve-classification",
    ),
]