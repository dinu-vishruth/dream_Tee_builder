from django.shortcuts import render

from shop import catalog
from shop.models import Product


def home(request):
    """Landing page. Mirrors the old `app/page.tsx` hero + highlights."""
    featured = list(Product.objects.filter(is_active=True)[:3])
    fallback = [] if featured else catalog.READY_PRODUCTS[:3]

    return render(
        request,
        "core/home.html",
        {
            "featured": featured,
            "fallback_products": fallback,
            "materials": catalog.MATERIALS,
            "styles": catalog.STYLES,
            "base_price": catalog.BASE_PRICE,
        },
    )
