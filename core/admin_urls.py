"""Store-admin panel routes, replacing the old /admin and /admin/products pages."""

from django.urls import path

from . import admin_views

app_name = "store_admin"

urlpatterns = [
    path("", admin_views.dashboard, name="dashboard"),
    path("products/", admin_views.product_list, name="products"),
    path("products/new/", admin_views.product_create, name="product_create"),
    path("products/<int:pk>/edit/", admin_views.product_edit, name="product_edit"),
    path("products/<int:pk>/delete/", admin_views.product_delete, name="product_delete"),
    path("products/sync/", admin_views.sync_catalog, name="product_sync"),
    path("orders/", admin_views.order_list, name="orders"),
    path("orders/<str:reference>/", admin_views.order_manage, name="order_manage"),
]
