"""Store-admin panel. Django-side replacement for the old /admin pages."""

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from orders.models import Order
from shop import catalog
from shop.models import CustomDesign, Product

from .decorators import admin_required
from .forms import OrderStatusForm, ProductForm


@admin_required
def dashboard(request):
    """Overview cards. The old dashboard showed "-" for every stat."""
    orders = Order.objects.all()
    revenue = (
        orders.exclude(status=Order.Status.CANCELLED).aggregate(total=Sum("total_amount"))["total"]
        or 0
    )
    status_counts = {
        row["status"]: row["n"] for row in orders.values("status").annotate(n=Count("id"))
    }

    return render(
        request,
        "core/admin/dashboard.html",
        {
            "section": "dashboard",
            "product_count": Product.objects.count(),
            "active_product_count": Product.objects.filter(is_active=True).count(),
            "user_count": get_user_model().objects.count(),
            "order_count": orders.count(),
            "design_count": CustomDesign.objects.count(),
            "revenue": revenue,
            "pending_count": status_counts.get(Order.Status.PENDING, 0),
            "recent_orders": orders.order_by("-created_at")[:8],
            "catalog_count": len(catalog.READY_PRODUCTS),
        },
    )


@admin_required
def product_list(request):
    """Products with a static-catalog fallback, like the old page's fallback chain."""
    products = Product.objects.order_by("-created_at")
    return render(
        request,
        "core/admin/products.html",
        {
            "section": "products",
            "products": products,
            "fallback_products": [] if products.exists() else catalog.READY_PRODUCTS,
            "catalog_count": len(catalog.READY_PRODUCTS),
        },
    )


@admin_required
def product_create(request):
    if request.method == "POST":
        form = ProductForm(request.POST)
        if form.is_valid():
            product = form.save()
            messages.success(request, f"Added {product.name}.")
            return redirect("store_admin:products")
    else:
        form = ProductForm()

    return render(
        request,
        "core/admin/product_form.html",
        {
            "section": "products",
            "form": form,
            "heading": "Add product",
            "submit_label": "Add product",
        },
    )


@admin_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if request.method == "POST":
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f"Updated {product.name}.")
            return redirect("store_admin:products")
    else:
        form = ProductForm(instance=product)

    return render(
        request,
        "core/admin/product_form.html",
        {
            "section": "products",
            "form": form,
            "product": product,
            "heading": f"Edit {product.name}",
            "submit_label": "Save changes",
        },
    )


@admin_required
@require_POST
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    name = product.name
    product.delete()
    messages.success(request, f"Deleted {name}.")
    return redirect("store_admin:products")


@admin_required
@require_POST
def sync_catalog(request):
    """Push the static catalog into the database.

    Same behaviour as the old POST /api/products/sync: match on name, create when
    missing, otherwise refresh description, price and image.
    """
    created = updated = 0
    for entry in catalog.READY_PRODUCTS:
        product = Product.objects.filter(name__iexact=entry.name).first()
        if product is None:
            Product.objects.create(
                name=entry.name,
                description=entry.description,
                price=entry.price,
                image_url=entry.image_url,
                material_id=entry.material_id,
                style_id=entry.style_id,
                base_color_id=entry.base_color_id,
                tags=list(entry.tags),
            )
            created += 1
        else:
            product.description = entry.description
            product.price = entry.price
            product.image_url = entry.image_url
            product.material_id = entry.material_id
            product.style_id = entry.style_id
            product.base_color_id = entry.base_color_id
            product.tags = list(entry.tags)
            product.save()
            updated += 1

    messages.success(request, f"Catalog synced: {created} created, {updated} updated.")
    return redirect("store_admin:products")


@admin_required
def order_list(request):
    """All orders, filterable by status. The old app never built this page."""
    orders = Order.objects.select_related("user").prefetch_related("items")
    status = request.GET.get("status") or ""
    if status in Order.Status.values:
        orders = orders.filter(status=status)

    return render(
        request,
        "core/admin/orders.html",
        {
            "section": "orders",
            "orders": orders.order_by("-created_at")[:200],
            "statuses": Order.Status.choices,
            "active_status": status,
        },
    )


@admin_required
def order_manage(request, reference):
    order = get_object_or_404(
        Order.objects.select_related("user").prefetch_related(
            "items__product", "items__custom_design", "tracking"
        ),
        reference=reference,
    )

    if request.method == "POST":
        form = OrderStatusForm(request.POST)
        if form.is_valid():
            status = form.cleaned_data["status"]
            tracking_number = form.cleaned_data["tracking_number"].strip()

            fields = ["updated_at"]
            if status != order.status:
                order.status = status
                fields.append("status")
            if tracking_number and tracking_number != (order.tracking_number or ""):
                order.tracking_number = tracking_number
                fields.append("tracking_number")

            if len(fields) > 1:
                order.save(update_fields=fields)

            order.add_tracking(
                status,
                form.cleaned_data["message"] or f"Status updated to {order.get_status_display()}",
                form.cleaned_data["location"],
            )
            messages.success(request, f"{order.reference} updated.")
            return redirect("store_admin:order_manage", reference=order.reference)
    else:
        form = OrderStatusForm(
            initial={"status": order.status, "tracking_number": order.tracking_number or ""}
        )

    return render(
        request,
        "core/admin/order_manage.html",
        {
            "section": "orders",
            "order": order,
            "form": form,
            "tracking": order.tracking.all(),
        },
    )
