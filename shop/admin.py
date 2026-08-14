from django.contrib import admin

from .models import CartItem, CustomDesign, Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "is_active", "material_id", "style_id", "created_at")
    list_filter = ("is_active", "material_id", "style_id")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("created_at", "updated_at")


@admin.register(CustomDesign)
class CustomDesignAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "material_id", "style_id", "color_id", "size", "unit_price")
    list_filter = ("material_id", "style_id", "color_id", "size")
    search_fields = ("name", "user__email")
    readonly_fields = ("created_at", "updated_at", "element_count")


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "quantity", "unit_price", "size", "created_at")
    list_filter = ("size",)
    search_fields = ("name", "user__email")
    readonly_fields = ("created_at", "updated_at")
