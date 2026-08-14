"""The design studio.

The old page was a 1100-line React component holding all state client-side; the
tee was only ever "added to cart" as a browser object. Here the page is server
rendered, the Konva canvas is driven by `static/js/builder.js`, and the finished
design is POSTed back so it lands in CustomDesign + CartItem.
"""

import json
from decimal import Decimal

from django.contrib import messages
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from shop import cart as cart_helpers
from shop import catalog
from shop.models import CustomDesign, Product

# Swatch palettes offered in the design studio (COLOR_THEMES in the old page).
COLOR_THEMES = [
    {"name": "Classic", "colors": ["#000000", "#FFFFFF", "#FF0000", "#0000FF", "#FFFF00"]},
    {"name": "Pastel", "colors": ["#FFB6C1", "#E6E6FA", "#B0E0E6", "#F0E68C", "#FFA07A"]},
    {"name": "Vibrant", "colors": ["#FF1493", "#00CED1", "#FFD700", "#FF4500", "#9370DB"]},
    {"name": "Monochrome", "colors": ["#000000", "#333333", "#666666", "#999999", "#CCCCCC"]},
    {"name": "Nature", "colors": ["#228B22", "#8B4513", "#FFD700", "#87CEEB", "#FF6347"]},
]

FONT_FAMILIES = [
    {"name": "Arial", "value": "Arial, sans-serif"},
    {"name": "Helvetica", "value": "Helvetica, sans-serif"},
    {"name": "Times New Roman", "value": "Times New Roman, serif"},
    {"name": "Georgia", "value": "Georgia, serif"},
    {"name": "Courier New", "value": "Courier New, monospace"},
    {"name": "Verdana", "value": "Verdana, sans-serif"},
    {"name": "Impact", "value": "Impact, sans-serif"},
    {"name": "Comic Sans", "value": "Comic Sans MS, cursive"},
    {"name": "Roboto", "value": "Roboto, sans-serif"},
    {"name": "Open Sans", "value": "Open Sans, sans-serif"},
]

# Tee silhouettes, reused by the JS preview. Long sleeve gets a wider outline.
TEE_PATHS = {
    "regular": (
        "M72 52 L96 38 Q112 34 128 38 L152 52 L184 86 L170 100 L154 88 "
        "L152 188 Q150 210 132 222 L92 222 Q74 210 72 188 L70 88 L54 100 L40 86 Z"
    ),
    "longsleeve": (
        "M72 40 L96 32 Q112 28 128 32 L152 40 L184 80 L170 96 L156 84 "
        "L152 200 Q150 220 132 232 L92 232 Q74 220 72 200 L68 84 L54 96 L40 80 Z"
    ),
}

MAX_QUANTITY = 50


def index(request):
    """Render the studio with the catalog serialized for the client."""
    prefill = _prefill_from_product(request.GET.get("product"))

    config = {
        "materials": [
            {
                "id": m.id,
                "label": m.label,
                "description": m.description,
                "costFactor": float(m.cost_factor),
            }
            for m in catalog.MATERIALS
        ],
        "styles": [
            {
                "id": s.id,
                "label": s.label,
                "description": s.description,
                "costFactor": float(s.cost_factor),
            }
            for s in catalog.STYLES
        ],
        "colors": [{"id": c.id, "label": c.label, "hex": c.hex} for c in catalog.COLORS],
        "sizes": catalog.SIZES,
        "defaultSize": catalog.DEFAULT_SIZE,
        "basePrice": float(catalog.BASE_PRICE),
        "designMultipliers": {k: float(v) for k, v in catalog.DESIGN_MULTIPLIERS.items()},
        "colorThemes": COLOR_THEMES,
        "fontFamilies": FONT_FAMILIES,
        "teePaths": TEE_PATHS,
        "maxQuantity": MAX_QUANTITY,
        "prefill": prefill,
        "csrfToken": get_token(request),
        "urls": {
            "price": reverse("builder:price"),
            "save": reverse("builder:save"),
            "cart": reverse("shop:cart"),
        },
    }

    return render(
        request,
        "builder/index.html",
        {
            "config": config,
            "materials": catalog.MATERIALS,
            "styles": catalog.STYLES,
            "colors": catalog.COLORS,
            "sizes": catalog.SIZES,
            "color_themes": COLOR_THEMES,
            "font_families": FONT_FAMILIES,
            "default_size": catalog.DEFAULT_SIZE,
            "prefill": prefill,
        },
    )


def _prefill_from_product(slug_or_id) -> dict:
    """Seed the studio from a shop product, for "customise this tee" links."""
    if not slug_or_id:
        return {}

    product = Product.objects.filter(slug=slug_or_id).first()
    if product is None and str(slug_or_id).isdigit():
        product = Product.objects.filter(pk=int(slug_or_id)).first()

    if product is not None:
        return {
            "materialId": product.material_id or "cotton",
            "styleId": product.style_id or "regular",
            "colorId": product.base_color_id or "black",
            "name": f"Custom {product.name}",
        }

    entry = catalog.READY_PRODUCTS_BY_ID.get(str(slug_or_id))
    if entry is not None:
        return {
            "materialId": entry.material_id,
            "styleId": entry.style_id,
            "colorId": entry.base_color_id,
            "name": f"Custom {entry.name}",
        }

    return {}


@require_POST
def price(request):
    """Live price for the current build. Mirrors `calculateCustomPrice`."""
    data = _json_body(request)
    quantity = _clamp_quantity(data.get("quantity"))
    element_count = int(data.get("elementCount") or 0)
    complexity = catalog.design_complexity_for(element_count)

    unit_price = catalog.calculate_custom_price(
        material_id=data.get("materialId") or "cotton",
        style_id=data.get("styleId") or "regular",
        design_complexity=complexity,
        quantity=quantity,
    )

    return JsonResponse(
        {
            "unitPrice": str(unit_price),
            "total": str(unit_price * quantity),
            "complexity": complexity,
            "quantity": quantity,
        }
    )


@require_POST
def save_design(request):
    """Persist the canvas and drop the tee in the cart.

    Accepts JSON (from the studio's fetch) or a normal form post so the page
    still works without JavaScript.
    """
    data = _json_body(request)
    design = _build_design(request, data)
    design.save()

    item = cart_helpers.add_to_cart(
        request,
        name=design.name,
        unit_price=design.unit_price,
        quantity=design.quantity,
        custom_design=design,
        size=design.size,
        color=design.color_id,
    )

    if _wants_json(request):
        return JsonResponse(
            {
                "success": True,
                "designId": design.pk,
                "itemId": item.pk,
                "unitPrice": str(design.unit_price),
                "total": str(item.line_total),
                "redirect": reverse("shop:cart"),
            },
            status=201,
        )

    messages.success(request, f"{design.name} added to your cart.")
    return redirect("shop:cart")


def _build_design(request, data) -> CustomDesign:
    design_data = data.get("designData") or {}
    if isinstance(design_data, str):
        try:
            design_data = json.loads(design_data or "{}")
        except ValueError:
            design_data = {}

    design = CustomDesign(
        user=request.user if request.user.is_authenticated else None,
        name=(data.get("name") or "Custom Dream Tee").strip()[:255] or "Custom Dream Tee",
        material_id=_valid(data.get("materialId"), catalog.MATERIALS_BY_ID, "cotton"),
        style_id=_valid(data.get("styleId"), catalog.STYLES_BY_ID, "regular"),
        color_id=_valid(data.get("colorId"), catalog.COLORS_BY_ID, "black"),
        size=catalog.normalize_size(data.get("size")),
        quantity=_clamp_quantity(data.get("quantity")),
        design_data=design_data,
        preview_image=data.get("previewImage") or None,
        view_side="back" if data.get("viewSide") == "back" else "front",
        notes=(data.get("notes") or "").strip() or None,
        unit_price=Decimal("0"),
    )
    design.recalculate_unit_price()
    return design


def _valid(value, lookup: dict, fallback: str) -> str:
    return value if value in lookup else fallback


def _clamp_quantity(value) -> int:
    try:
        quantity = int(value)
    except (TypeError, ValueError):
        quantity = 1
    return max(1, min(MAX_QUANTITY, quantity))


def _json_body(request) -> dict:
    if _wants_json(request):
        try:
            data = json.loads(request.body or b"{}")
        except (ValueError, UnicodeDecodeError):
            return {}
        return data if isinstance(data, dict) else {}
    return request.POST.dict()


def _wants_json(request) -> bool:
    return bool(request.content_type and "application/json" in request.content_type)
