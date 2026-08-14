from django.contrib import admin

from .models import Order, OrderItem, OrderTracking


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    fields = ("name", "quantity", "unit_price", "size", "color", "product", "custom_design")
    autocomplete_fields = ("product",)


class OrderTrackingInline(admin.TabularInline):
    model = OrderTracking
    extra = 1
    fields = ("status", "message", "location", "created_at")
    readonly_fields = ("created_at",)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "reference",
        "user",
        "status",
        "payment_method",
        "total_amount",
        "created_at",
    )
    list_filter = ("status", "payment_method", "created_at")
    search_fields = ("reference", "shipping_name", "shipping_email", "tracking_number")
    readonly_fields = ("reference", "created_at", "updated_at")
    inlines = [OrderItemInline, OrderTrackingInline]
    fieldsets = (
        (None, {"fields": ("reference", "user", "status", "payment_method", "total_amount")}),
        (
            "Shipping",
            {
                "fields": (
                    "shipping_name",
                    "shipping_email",
                    "shipping_phone",
                    "shipping_address",
                    "shipping_city",
                    "shipping_state",
                    "shipping_zip",
                    "shipping_country",
                )
            },
        ),
        ("Fulfilment", {"fields": ("tracking_number", "notes")}),
        ("Timestamps", {"fields": ("created_at", "updated_at")}),
    )

    def save_model(self, request, obj, form, change):
        """Log a tracking entry whenever an admin moves the status forward."""
        status_changed = change and "status" in form.changed_data
        super().save_model(request, obj, form, change)
        if status_changed:
            obj.add_tracking(obj.status, f"Status updated to {obj.get_status_display()}")


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("name", "order", "quantity", "unit_price", "size", "color")
    search_fields = ("name", "order__reference")
    list_filter = ("size",)


@admin.register(OrderTracking)
class OrderTrackingAdmin(admin.ModelAdmin):
    list_display = ("order", "status", "location", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("order__reference", "message", "location")
