from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.db.models import Q
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from . import catalog, cart as cart_service
from .models import Product


def _redirect_back(request, fallback="shop:cart"):
    referer = request.META.get("HTTP_REFERER")
    if referer:
        return HttpResponseRedirect(referer)
    return redirect(fallback)


def index(request):
    """Shop listing.

    Falls back to the static catalog when the database has no products, the same
    behaviour the old /shop page had when /api/products came back empty.
    """
    query = (request.GET.get("q") or "").strip()
    products = Product.objects.filter(is_active=True)
    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query))

    products = list(products)
    fallback_products = [] if products else catalog.READY_PRODUCTS

    return render(
        request,
        "shop/index.html",
        {
            "products": products,
            "fallback_products": fallback_products,
            "query": query,
            "sizes": catalog.SIZES,
            "default_size": catalog.DEFAULT_SIZE,
            "colors": catalog.COLORS,
        },
    )


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    related = Product.objects.filter(is_active=True).exclude(pk=product.pk)[:3]
    return render(
        request,
        "shop/product_detail.html",
        {
            "product": product,
            "related": related,
            "sizes": catalog.SIZES,
            "default_size": catalog.DEFAULT_SIZE,
        },
    )


@require_POST
def add_ready_product(request, product_id):
    """Add a ready-made product to the cart."""
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    size = catalog.normalize_size(request.POST.get("size"))

    try:
        quantity = max(1, int(request.POST.get("quantity") or 1))
    except (TypeError, ValueError):
        quantity = 1

    cart_service.add_to_cart(
        request,
        name=product.name,
        unit_price=product.price,
        quantity=quantity,
        product=product,
        size=size,
        color=product.base_color_id or "black",
    )
    messages.success(request, f"Added {product.name} to your cart.")
    return redirect("shop:cart")


@require_POST
def add_catalog_product(request, catalog_id):
    """Add a static catalog item, creating the Product row on first use.

    The old checkout route did this lazily ("find or create product"); doing it
    at add-to-cart time keeps order items linked to a real product.
    """
    catalog_product = catalog.READY_PRODUCTS_BY_ID.get(catalog_id)
    if catalog_product is None:
        messages.error(request, "That product is no longer available.")
        return redirect("shop:index")

    product, _ = Product.objects.get_or_create(
        name=catalog_product.name,
        defaults={
            "description": catalog_product.description,
            "price": catalog_product.price,
            "image_url": catalog_product.image_url,
            "material_id": catalog_product.material_id,
            "style_id": catalog_product.style_id,
            "base_color_id": catalog_product.base_color_id,
            "tags": catalog_product.tags,
        },
    )

    size = catalog.normalize_size(request.POST.get("size"))
    cart_service.add_to_cart(
        request,
        name=product.name,
        unit_price=product.price,
        quantity=1,
        product=product,
        size=size,
        color=product.base_color_id or "black",
    )
    messages.success(request, f"Added {product.name} to your cart.")
    return redirect("shop:cart")


def cart(request):
    items = list(cart_service.get_cart_items(request))
    totals = cart_service.cart_totals(request)
    return render(
        request,
        "shop/cart.html",
        {
            "items": items,
            "subtotal": totals["subtotal"],
            "item_count": totals["count"],
            "sizes": catalog.SIZES,
        },
    )


@require_POST
def update_cart_item(request, item_id):
    raw = request.POST.get("quantity", "1")
    try:
        quantity = int(Decimal(raw))
    except (TypeError, ValueError, InvalidOperation):
        messages.error(request, "Enter a valid quantity.")
        return redirect("shop:cart")

    item = cart_service.update_quantity(request, item_id, quantity)
    if item is None:
        messages.success(request, "Item removed from your cart.")
    else:
        messages.success(request, "Cart updated.")
    return redirect("shop:cart")


@require_POST
def remove_cart_item(request, item_id):
    if cart_service.remove_item(request, item_id):
        messages.success(request, "Item removed from your cart.")
    else:
        messages.error(request, "That item is no longer in your cart.")
    return redirect("shop:cart")


@require_POST
def clear_cart(request):
    removed = cart_service.clear_cart(request)
    if removed:
        messages.success(request, "Cart cleared.")
    return redirect("shop:cart")
