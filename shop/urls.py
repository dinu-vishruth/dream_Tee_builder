from django.urls import path

from . import views


app_name = "shop"

urlpatterns = [
    path("", views.index, name="index"),
    path("cart/", views.cart, name="cart"),
    path("cart/clear/", views.clear_cart, name="clear_cart"),
    path("cart/<int:item_id>/update/", views.update_cart_item, name="update_cart_item"),
    path("cart/<int:item_id>/remove/", views.remove_cart_item, name="remove_cart_item"),
    path("add/<int:product_id>/", views.add_ready_product, name="add_ready_product"),
    path("add-catalog/<slug:catalog_id>/", views.add_catalog_product, name="add_catalog_product"),
    path("<slug:slug>/", views.product_detail, name="product_detail"),
]
