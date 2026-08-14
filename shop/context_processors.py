from .cart import cart_totals


def cart_summary(request):
    """Cart badge data for the navbar on every page."""
    if not hasattr(request, "session"):
        return {}
    totals = cart_totals(request)
    return {"cart_count": totals["count"], "cart_subtotal": totals["subtotal"]}
