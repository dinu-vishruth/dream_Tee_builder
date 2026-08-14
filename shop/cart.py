"""Cart helpers.

The old app kept the cart in a zustand store in the browser, so it was lost on
refresh and never reached the database. Here a cart is a set of CartItem rows
keyed by user when signed in, or by session key when anonymous. `merge_session_cart`
moves an anonymous cart onto the account at login/signup so nothing is lost.
"""

from decimal import Decimal

from django.db import transaction
from django.db.models import DecimalField, ExpressionWrapper, F, Sum

from .models import CartItem


def _ensure_session_key(request) -> str:
    if not request.session.session_key:
        request.session.save()
    return request.session.session_key


def pre_login_session_key(request) -> str | None:
    """The session key to hand to `merge_session_cart` after logging in.

    Read this *before* calling `login()`, which rotates the key and would
    otherwise orphan the anonymous cart rows.
    """
    return request.session.session_key


def cart_owner_filter(request) -> dict:
    """Lookup kwargs identifying the current cart owner."""
    if request.user.is_authenticated:
        return {"user": request.user}
    return {"session_key": _ensure_session_key(request), "user__isnull": True}


def get_cart_items(request):
    """Cart lines for this visitor, newest first."""
    return (
        CartItem.objects.filter(**cart_owner_filter(request))
        .select_related("product", "custom_design")
        .order_by("-created_at")
    )


def add_to_cart(
    request,
    *,
    name: str,
    unit_price: Decimal,
    quantity: int = 1,
    product=None,
    custom_design=None,
    size: str | None = None,
    color: str | None = None,
) -> CartItem:
    """Add a line, merging into an identical existing line.

    Matches the old store's `addItem`, which bumped the quantity when id, type,
    size and colour all matched. Custom designs are always separate lines since
    each carries its own artwork.
    """
    quantity = max(1, int(quantity or 1))
    owner = cart_owner_filter(request)

    if custom_design is None:
        existing = (
            CartItem.objects.filter(
                product=product,
                custom_design__isnull=True,
                size=size,
                color=color,
                **owner,
            )
            .order_by("created_at")
            .first()
        )
        if existing is not None:
            existing.quantity += quantity
            existing.unit_price = unit_price
            existing.save(update_fields=["quantity", "unit_price", "updated_at"])
            return existing

    return CartItem.objects.create(
        user=request.user if request.user.is_authenticated else None,
        session_key=None if request.user.is_authenticated else _ensure_session_key(request),
        product=product,
        custom_design=custom_design,
        name=name,
        quantity=quantity,
        unit_price=unit_price,
        size=size,
        color=color,
    )


def update_quantity(request, item_id: int, quantity: int) -> CartItem | None:
    """Set a line's quantity, deleting it at zero (as the old PUT route did)."""
    item = CartItem.objects.filter(pk=item_id, **cart_owner_filter(request)).first()
    if item is None:
        return None

    quantity = int(quantity)
    if quantity <= 0:
        item.delete()
        return None

    item.quantity = quantity
    if item.custom_design_id:
        # Quantity discounts change the unit price of a custom tee.
        design = item.custom_design
        design.quantity = quantity
        design.recalculate_unit_price()
        design.save(update_fields=["quantity", "unit_price", "updated_at"])
        item.unit_price = design.unit_price
    item.save(update_fields=["quantity", "unit_price", "updated_at"])
    return item


def remove_item(request, item_id: int) -> bool:
    deleted, _ = CartItem.objects.filter(pk=item_id, **cart_owner_filter(request)).delete()
    return bool(deleted)


def clear_cart(request) -> int:
    deleted, _ = CartItem.objects.filter(**cart_owner_filter(request)).delete()
    return deleted


def cart_totals(request) -> dict:
    """Item count and subtotal for the current cart."""
    line_total = ExpressionWrapper(
        F("unit_price") * F("quantity"), output_field=DecimalField(max_digits=12, decimal_places=2)
    )
    aggregate = CartItem.objects.filter(**cart_owner_filter(request)).aggregate(
        count=Sum("quantity"), subtotal=Sum(line_total)
    )
    subtotal = aggregate["subtotal"] or Decimal("0")
    return {
        "count": aggregate["count"] or 0,
        # SQLite hands back an unquantized Decimal, so pin the scale here to keep
        # every money value two-place, templates and JSON alike.
        "subtotal": subtotal.quantize(Decimal("0.01")),
    }


@transaction.atomic
def merge_session_cart(request, session_key: str | None = None) -> int:
    """Attach an anonymous session cart to the user who just signed in.

    `django.contrib.auth.login()` cycles the session key, so the rows added
    while anonymous are still keyed to the pre-login key. Callers must capture
    that key before logging in and pass it here (see `pre_login_session_key`).
    """
    if not request.user.is_authenticated:
        return 0

    session_key = session_key or request.session.session_key
    if not session_key:
        return 0

    orphans = list(
        CartItem.objects.filter(session_key=session_key, user__isnull=True).select_related(
            "custom_design"
        )
    )
    if not orphans:
        return 0

    merged = 0
    for item in orphans:
        twin = None
        if item.custom_design_id is None:
            twin = CartItem.objects.filter(
                user=request.user,
                product=item.product,
                custom_design__isnull=True,
                size=item.size,
                color=item.color,
            ).first()

        if twin is not None:
            twin.quantity += item.quantity
            twin.save(update_fields=["quantity", "updated_at"])
            item.delete()
        else:
            if item.custom_design_id and item.custom_design.user_id is None:
                item.custom_design.user = request.user
                item.custom_design.save(update_fields=["user", "updated_at"])
            item.user = request.user
            item.session_key = None
            item.save(update_fields=["user", "session_key", "updated_at"])
        merged += 1

    return merged
