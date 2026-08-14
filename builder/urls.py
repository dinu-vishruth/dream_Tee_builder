from django.urls import path

from . import views

app_name = "builder"

urlpatterns = [
    path("", views.index, name="index"),
    path("price/", views.price, name="price"),
    path("save/", views.save_design, name="save"),
]
