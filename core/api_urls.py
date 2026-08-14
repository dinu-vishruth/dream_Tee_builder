"""JSON API mirroring the old Next.js route handlers under /api.

Kept so anything already calling these endpoints (and the builder's own fetches)
keeps working after the migration.
"""

from django.urls import path

from . import api_views

app_name = "api"

urlpatterns = [
    path("auth/session/", api_views.session, name="session"),
    path("auth/login/", api_views.login_api, name="login"),
    path("auth/logout/", api_views.logout_api, name="logout"),
    path("auth/signup/", api_views.signup_api, name="signup"),
    path("products/", api_views.products, name="products"),
    path("products/by-name/", api_views.product_by_name, name="product_by_name"),
    path("products/sync/", api_views.products_sync, name="products_sync"),
    path("products/<int:pk>/", api_views.product_detail, name="product_detail"),
    path("cart/", api_views.cart, name="cart"),
    path("orders/", api_views.orders, name="orders"),
    path("orders/<str:reference>/tracking/", api_views.order_tracking, name="order_tracking"),
    path("designs/", api_views.designs, name="designs"),
]
