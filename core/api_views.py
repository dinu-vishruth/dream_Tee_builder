"""JSON endpoints matching the old Next.js /api routes.

Differences from the original, all deliberate:
  * Session auth uses Django's signed session cookie instead of a hand-rolled
    `session-token` row, so the old Session table is gone.
  * Cart and order prices are recalculated server-side; the old routes stored
    whatever `unitPrice` the browser sent.
  * Anonymous visitors get a session cart rather than a 401.
"""

import json
from decimal import Decimal, InvalidOperation
from functools import wraps

from django.contrib.auth import authenticate, get_user_model, login, logout
from django.db import transaction
from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST, require_http_methods

from orders.models import Order
from shop import cart as cart_helpers
from shop import catalog
from shop.models import CustomDesign, Product

User = get_user_model()


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #


def _body(request) -> dict:
    """Parse a JSON request body, tolerating form posts."""
    if request.content_type and "application/json" in request.content_type:
        try:
            data = json.loads(request.body or b"{}")
        except (ValueError, UnicodeDecodeError):
            return {}
        return data if isinstance(data, dict) else {}
    return request.POST.dict()


def _error(message: str, status: int = 400) -> JsonResponse:
    return JsonResponse({"error": message}, status=status)


def api_admin_required(view_func):
    """Admin guard that answers with JSON 401, as the old routes did."""

    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated or not getattr(request.user, "is_admin", False):
            return _error("Unauthorized", status=401)
        return view_func(request, *args, **kwargs)

    return _wrapped


def _decimal(value, default=None):
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return default


def _user_json(user) -> dict:
    return {
        "id": user.pk,
        "email": user.email,
        "name": user.name,
        "role": user.role,
    }


def _product_json(product: Product) -> dict:
    return {
        "id": product.pk,
        "name": product.name,
        "slug": product.slug,
        "description": product.description,
        "price": str(product.price),
        "imageUrl": product.image_url,
        "isActive": product.is_active,
        "materialId": product.material_id,
        "styleId": product.style_id,
        "baseColorId": product.base_color_id,
        "tags": product.tags or [],
        "createdAt": product.created_at.isoformat(),
    }


def _cart_item_json(item) -> dict:
    return {
        "id": item.pk,
        "name": item.name,
        "type": "custom" if item.is_custom else "ready",
        "quantity": item.quantity,
        "unitPrice": str(item.unit_price),
        "lineTotal": str(item.line_total),
        "size": item.size,
        "color": item.color,
        "thumbnailColor": item.thumbnail_color,
        "productId": item.product_id,
        "customDesignId": item.custom_design_id,
        "previewImage": item.preview_image,
    }


def _order_json(order: Order) -> dict:
    return {
        "id": order.pk,
        "reference": order.reference,
        "status": order.status,
        "statusLabel": order.get_status_display(),
        "paymentMethod": order.payment_method,
        "totalAmount": str(order.total_amount),
        "trackingNumber": order.tracking_number,
        "createdAt": order.created_at.isoformat(),
        "shipping": {
            "name": order.shipping_name,
            "email": order.shipping_email,
            "phone": order.shipping_phone,
            "address": order.shipping_address,
            "city": order.shipping_city,
            "state": order.shipping_state,
            "zip": order.shipping_zip,
            "country": order.shipping_country,
        },
        "items": [
            {
                "id": item.pk,
                "name": item.name,
                "quantity": item.quantity,
                "unitPrice": str(item.unit_price),
                "size": item.size,
                "color": item.color,
                "productId": item.product_id,
                "customDesignId": item.custom_design_id,
            }
            for item in order.items.all()
        ],
        "tracking": [_tracking_json(entry) for entry in order.tracking.all()],
    }


def _tracking_json(entry) -> dict:
    return {
        "id": entry.pk,
        "status": entry.status,
        "statusLabel": entry.get_status_display(),
        "message": entry.message,
        "location": entry.location,
        "createdAt": entry.created_at.isoformat(),
    }


# --------------------------------------------------------------------------- #
# auth
# --------------------------------------------------------------------------- #


@require_GET
def session(request):
    """GET /api/auth/session — 401 when signed out, as before."""
    if not request.user.is_authenticated:
        return JsonResponse({"authenticated": False}, status=401)
    return JsonResponse({"authenticated": True, "user": _user_json(request.user)})


@require_POST
def login_api(request):
    data = _body(request)
    email = (data.get("email") or "").strip()
    password = data.get("password") or ""

    if not email or not password:
        return _error("Email and password are required")

    user = authenticate(request, username=email, password=password)
    if user is None:
        return _error("Invalid email or password", status=401)

    # Captured before login(), which rotates the session key the cart is under.
    session_key = cart_helpers.pre_login_session_key(request)
    login(request, user)
    cart_helpers.merge_session_cart(request, session_key)
    return JsonResponse({"success": True, "user": _user_json(user)})


@require_POST
def logout_api(request):
    logout(request)
    return JsonResponse({"success": True})


@require_POST
def signup_api(request):
    data = _body(request)
    email = (data.get("email") or "").strip()
    password = data.get("password") or ""
    name = (data.get("name") or "").strip()

    if not email or not password or not name:
        return _error("Email, password, and name are required")

    if User.objects.filter(email__iexact=email).exists():
        return _error("User with this email already exists", status=409)

    if len(password) < 6:
        return _error("Password must be at least 6 characters")

    user = User.objects.create_user(email=email, password=password, name=name)
    session_key = cart_helpers.pre_login_session_key(request)
    login(request, user, backend="accounts.backends.EmailBackend")
    cart_helpers.merge_session_cart(request, session_key)
    return JsonResponse({"success": True, "user": _user_json(user)}, status=201)


# --------------------------------------------------------------------------- #
# products
# --------------------------------------------------------------------------- #


@require_http_methods(["GET", "POST"])
def products(request):
    if request.method == "GET":
        queryset = Product.objects.order_by("-created_at")
        if request.GET.get("active") == "1":
            queryset = queryset.filter(is_active=True)
        return JsonResponse({"products": [_product_json(p) for p in queryset]})

    return _create_product(request)


@api_admin_required
def _create_product(request):
    data = _body(request)
    name = (data.get("name") or "").strip()
    price = _decimal(data.get("price"))

    if not name or price is None:
        return _error("Name and price are required")

    product = Product.objects.create(
        name=name,
        description=data.get("description") or None,
        price=price,
        image_url=data.get("imageUrl") or data.get("image_url") or None,
        material_id=data.get("materialId") or None,
        style_id=data.get("styleId") or None,
        base_color_id=data.get("baseColorId") or None,
    )
    return JsonResponse({"product": _product_json(product)}, status=201)


@require_http_methods(["GET", "PUT", "PATCH", "DELETE"])
def product_detail(request, pk):
    product = Product.objects.filter(pk=pk).first()
    if product is None:
        return _error("Product not found", status=404)

    if request.method == "GET":
        return JsonResponse({"product": _product_json(product)})

    return _mutate_product(request, product)


@api_admin_required
def _mutate_product(request, product):
    if request.method == "DELETE":
        product.delete()
        return JsonResponse({"success": True})

    data = _body(request)
    if "name" in data and data["name"]:
        product.name = data["name"].strip()
    if "description" in data:
        product.description = data["description"] or None
    if "price" in data:
        price = _decimal(data["price"])
        if price is None:
            return _error("Invalid price")
        product.price = price
    for key, field in (
        ("imageUrl", "image_url"),
        ("materialId", "material_id"),
        ("styleId", "style_id"),
        ("baseColorId", "base_color_id"),
    ):
        if key in data:
            setattr(product, field, data[key] or None)
    if "isActive" in data:
        product.is_active = bool(data["isActive"])

    product.save()
    return JsonResponse({"product": _product_json(product)})


@require_GET
def product_by_name(request):
    """GET /api/products/by-name?name=… — first case-insensitive match."""
    name = request.GET.get("name")
    if not name:
        return _error("Name parameter is required")

    product = Product.objects.filter(name__icontains=name).first()
    return JsonResponse({"product": _product_json(product) if product else None})


@api_admin_required
@require_POST
def products_sync(request):
    """POST /api/products/sync — copy the static catalog into the database."""
    synced = []
    for entry in catalog.READY_PRODUCTS:
        product = Product.objects.filter(name__iexact=entry.name).first()
        if product is None:
            product = Product(name=entry.name)
        product.description = entry.description
        product.price = entry.price
        product.image_url = entry.image_url
        product.material_id = entry.material_id
        product.style_id = entry.style_id
        product.base_color_id = entry.base_color_id
        product.tags = list(entry.tags)
        product.save()
        synced.append(product)

    return JsonResponse(
        {
            "success": True,
            "message": f"Synced {len(synced)} products",
            "products": [_product_json(p) for p in synced],
        }
    )


# --------------------------------------------------------------------------- #
# cart
# --------------------------------------------------------------------------- #


@require_http_methods(["GET", "POST", "PUT", "DELETE"])
def cart(request):
    """The old /api/cart, but session carts work for anonymous visitors too."""
    if request.method == "GET":
        items = cart_helpers.get_cart_items(request)
        totals = cart_helpers.cart_totals(request)
        return JsonResponse(
            {
                "items": [_cart_item_json(item) for item in items],
                "count": totals["count"],
                "subtotal": str(totals["subtotal"]),
            }
        )

    if request.method == "POST":
        data = _body(request)
        quantity = int(data.get("quantity") or 1)
        design_id = data.get("customDesignId") or data.get("custom_design_id")
        product_id = data.get("productId") or data.get("product_id")

        design = None
        product = None

        if design_id:
            design = CustomDesign.objects.filter(pk=design_id).first()
            if design is None:
                return _error("Design not found", status=404)
            if design.user_id and design.user_id != request.user.pk:
                return _error("Design not found", status=404)
            design.quantity = max(1, quantity)
            design.recalculate_unit_price()
            design.save(update_fields=["quantity", "unit_price", "updated_at"])
            name = data.get("name") or design.name
            unit_price = design.unit_price
            size = design.size
            color = design.color_id
        elif product_id:
            product = Product.objects.filter(pk=product_id).first()
            if product is None:
                return _error("Product not found", status=404)
            name = data.get("name") or product.name
            unit_price = product.price
            size = catalog.normalize_size(data.get("size"))
            color = data.get("color") or product.base_color_id or "black"
        else:
            return _error("productId or customDesignId is required")

        item = cart_helpers.add_to_cart(
            request,
            name=name,
            unit_price=unit_price,
            quantity=quantity,
            product=product,
            custom_design=design,
            size=size,
            color=color,
        )
        return JsonResponse({"item": _cart_item_json(item)}, status=201)

    if request.method == "PUT":
        data = _body(request)
        item_id = data.get("itemId") or data.get("item_id")
        quantity = data.get("quantity")
        if not item_id or quantity is None:
            return _error("Item ID and quantity are required")

        item = cart_helpers.update_quantity(request, int(item_id), int(quantity))
        if item is None:
            if int(quantity) <= 0:
                return JsonResponse({"success": True, "deleted": True})
            return _error("Item not found", status=404)
        return JsonResponse({"item": _cart_item_json(item)})

    item_id = request.GET.get("itemId")
    if not item_id:
        cleared = cart_helpers.clear_cart(request)
        return JsonResponse({"success": True, "cleared": cleared})

    if not cart_helpers.remove_item(request, int(item_id)):
        return _error("Item not found", status=404)
    return JsonResponse({"success": True})


# --------------------------------------------------------------------------- #
# designs
# --------------------------------------------------------------------------- #


@require_http_methods(["GET", "POST"])
def designs(request):
    """Save or list builder designs. The old app had no endpoint for this."""
    if request.method == "GET":
        if not request.user.is_authenticated:
            return _error("Unauthorized", status=401)
        saved = request.user.custom_designs.order_by("-created_at")[:50]
        return JsonResponse(
            {
                "designs": [
                    {
                        "id": design.pk,
                        "name": design.name,
                        "summary": design.summary,
                        "unitPrice": str(design.unit_price),
                        "quantity": design.quantity,
                        "previewImage": design.preview_image,
                        "createdAt": design.created_at.isoformat(),
                    }
                    for design in saved
                ]
            }
        )

    data = _body(request)
    design = CustomDesign(
        user=request.user if request.user.is_authenticated else None,
        name=(data.get("name") or "Custom Dream Tee").strip()[:255],
        material_id=data.get("materialId") or "cotton",
        style_id=data.get("styleId") or "regular",
        color_id=data.get("colorId") or "black",
        size=catalog.normalize_size(data.get("size")),
        quantity=max(1, int(data.get("quantity") or 1)),
        design_data=data.get("designData") or {},
        preview_image=data.get("previewImage") or None,
        view_side=data.get("viewSide") or "front",
        notes=data.get("notes") or None,
        unit_price=Decimal("0"),
    )
    design.recalculate_unit_price()
    design.save()

    return JsonResponse(
        {
            "design": {
                "id": design.pk,
                "name": design.name,
                "unitPrice": str(design.unit_price),
                "summary": design.summary,
            }
        },
        status=201,
    )


# --------------------------------------------------------------------------- #
# orders
# --------------------------------------------------------------------------- #


@require_http_methods(["GET", "POST"])
def orders(request):
    if not request.user.is_authenticated:
        return _error("Unauthorized", status=401)

    if request.method == "GET":
        queryset = (
            Order.objects.filter(user=request.user)
            .prefetch_related("items", "tracking")
            .order_by("-created_at")
        )
        return JsonResponse({"orders": [_order_json(order) for order in queryset]})

    return _create_order(request)


@transaction.atomic
def _create_order(request):
    """POST /api/orders — build the order from the stored cart.

    The old route accepted an `items` array with client-side prices. That is
    ignored here: the signed-in user's cart rows are the source of truth.
    """
    data = _body(request)
    required = {
        "shippingName": "shipping_name",
        "shippingEmail": "shipping_email",
        "shippingAddress": "shipping_address",
        "shippingCity": "shipping_city",
        "shippingZip": "shipping_zip",
    }
    values = {}
    for key, field in required.items():
        value = (data.get(key) or data.get(field) or "").strip()
        if not value:
            return _error("Missing required order information")
        values[field] = value

    payment_method = data.get("paymentMethod") or data.get("payment_method")
    if payment_method not in Order.PaymentMethod.values:
        return _error("Invalid payment method")

    items = list(cart_helpers.get_cart_items(request))
    if not items:
        return _error("Cart is empty")

    order = Order(
        user=request.user,
        payment_method=payment_method,
        status=Order.Status.PENDING,
        shipping_phone=(data.get("shippingPhone") or "").strip() or None,
        shipping_state=(data.get("shippingState") or "").strip() or None,
        shipping_country=(data.get("shippingCountry") or "").strip() or "US",
        notes=(data.get("notes") or "").strip() or None,
        total_amount=sum((item.line_total for item in items), Decimal("0.00")),
        **values,
    )
    order.save()

    for item in items:
        order.items.create(
            product=item.product,
            custom_design=item.custom_design,
            name=item.name,
            quantity=item.quantity,
            unit_price=item.unit_price,
            size=item.size,
            color=item.color,
        )

    order.add_tracking(Order.Status.PENDING, "Order placed successfully")
    cart_helpers.clear_cart(request)

    return JsonResponse({"order": _order_json(order)}, status=201)


@require_GET
def order_tracking(request, reference):
    if not request.user.is_authenticated:
        return _error("Unauthorized", status=401)

    order = (
        Order.objects.filter(reference=reference, user=request.user)
        .prefetch_related("items", "tracking")
        .first()
    )
    if order is None:
        return _error("Order not found", status=404)

    return JsonResponse(
        {
            "order": _order_json(order),
            "tracking": [_tracking_json(entry) for entry in order.tracking.all()],
        }
    )
