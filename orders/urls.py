from django.urls import path

from . import views

app_name = "orders"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("checkout/", views.checkout, name="checkout"),
    path("<str:reference>/", views.order_detail, name="detail"),
    path("<str:reference>/cancel/", views.cancel_order, name="cancel"),
    path("<str:reference>/reorder/", views.reorder, name="reorder"),
]
