from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from shop import cart as cart_helpers

from .forms import CheckoutForm
from .models import Order


@login_required
def checkout(request):
    """Shipping + payment, then create the order from the server-side cart.

    The old flow trusted prices posted by the browser; here the lines come from
    the user's CartItem rows so the total can't be tampered with.
    """
    items = list(cart_helpers.get_cart_items(request))
    if not items:
        messages.info(request, "Your cart is empty.")
        return redirect("shop:cart")

    totals = cart_helpers.cart_totals(request)

    if request.method == "POST":
        form = CheckoutForm(request.POST, user=request.user)
        if form.is_valid():
            order = place_order(request, form, items)
            messages.success(request, f"Order {order.reference} placed. Thank you!")
            return redirect("orders:detail", reference=order.reference)
    else:
        form = CheckoutForm(user=request.user)

    return render(
        request,
        "orders/checkout.html",
        {
            "form": form,
            "items": items,
            "subtotal": totals["subtotal"],
            "item_count": totals["count"],
        },
    )


@transaction.atomic
def place_order(request, form: CheckoutForm, items) -> Order:
    """Turn the cart into an Order + OrderItems + first tracking entry."""
    order = form.save(commit=False)
    order.user = request.user
    order.total_amount = sum((item.line_total for item in items), Decimal("0.00"))
    order.status = Order.Status.PENDING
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
    return order


@login_required
def dashboard(request):
    """Orders and saved designs. The old page showed hard-coded mock data."""
    orders = (
        Order.objects.filter(user=request.user)
        .prefetch_related("items", "tracking")
        .order_by("-created_at")[:50]
    )
    designs = request.user.custom_designs.order_by("-created_at")[:12]
    open_orders = [order for order in orders if order.is_open]

    return render(
        request,
        "orders/dashboard.html",
        {
            "orders": orders,
            "designs": designs,
            "open_count": len(open_orders),
            "highlight": request.GET.get("order") or "",
        },
    )


@login_required
def order_detail(request, reference):
    order = get_object_or_404(
        Order.objects.prefetch_related("items__product", "items__custom_design", "tracking"),
        reference=reference,
        user=request.user,
    )
    return render(
        request,
        "orders/detail.html",
        {
            "order": order,
            "tracking": order.tracking.all(),
            "status_steps": _status_steps(order),
        },
    )


@login_required
@require_POST
def cancel_order(request, reference):
    """Let a customer cancel while the order is still pending."""
    order = get_object_or_404(Order, reference=reference, user=request.user)

    if order.status != Order.Status.PENDING:
        messages.error(request, "This order can no longer be cancelled.")
    else:
        order.status = Order.Status.CANCELLED
        order.save(update_fields=["status", "updated_at"])
        order.add_tracking(Order.Status.CANCELLED, "Cancelled by customer")
        messages.success(request, f"Order {order.reference} cancelled.")

    return redirect("orders:detail", reference=order.reference)


@login_required
@require_POST
def reorder(request, reference):
    """Put an old order's lines back in the cart."""
    order = get_object_or_404(
        Order.objects.prefetch_related("items"), reference=reference, user=request.user
    )

    added = 0
    for item in order.items.all():
        if item.product_id is None and item.custom_design_id is None:
            continue
        cart_helpers.add_to_cart(
            request,
            name=item.name,
            unit_price=item.unit_price,
            quantity=item.quantity,
            product=item.product,
            custom_design=item.custom_design,
            size=item.size,
            color=item.color,
        )
        added += 1

    if added:
        messages.success(request, f"Added {added} item(s) from {order.reference} to your cart.")
        return redirect("shop:cart")

    messages.error(request, "Nothing from that order is still available.")
    return redirect("orders:detail", reference=order.reference)


def _status_steps(order: Order) -> list[dict]:
    """Timeline steps for the tracking view, with the reached ones marked."""
    flow = [
        (Order.Status.PENDING, "Order placed"),
        (Order.Status.PROCESSING, "Preparing artwork"),
        (Order.Status.PRINTED, "Printed"),
        (Order.Status.SHIPPED, "Shipped"),
        (Order.Status.DELIVERED, "Delivered"),
    ]

    if order.status == Order.Status.CANCELLED:
        return [
            {"status": Order.Status.PENDING, "label": "Order placed", "done": True, "current": False},
            {
                "status": Order.Status.CANCELLED,
                "label": "Cancelled",
                "done": True,
                "current": True,
            },
        ]

    try:
        current_index = [status for status, _ in flow].index(Order.Status(order.status))
    except ValueError:
        current_index = 0

    return [
        {
            "status": status,
            "label": label,
            "done": index <= current_index,
            "current": index == current_index,
        }
        for index, (status, label) in enumerate(flow)
    ]
