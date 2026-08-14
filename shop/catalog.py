"""Static product catalog and custom-tee pricing.

Direct port of the original `data/catalog.ts`. The values (cost factors, base
price, quantity discounts) are unchanged so prices match the old app exactly.
Money is handled with Decimal here rather than JS floats.
"""

from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from typing import Literal


DesignComplexity = Literal["simple", "medium", "complex"]


@dataclass(frozen=True)
class MaterialOption:
    id: str
    label: str
    description: str
    cost_factor: Decimal


@dataclass(frozen=True)
class StyleOption:
    id: str
    label: str
    description: str
    cost_factor: Decimal


@dataclass(frozen=True)
class ColorOption:
    id: str
    label: str
    hex: str


@dataclass(frozen=True)
class CatalogProduct:
    id: str
    name: str
    description: str
    material_id: str
    style_id: str
    base_color_id: str
    price: Decimal
    image_url: str
    tags: list[str] = field(default_factory=list)


MATERIALS: list[MaterialOption] = [
    MaterialOption(
        id="cotton",
        label="Soft Cotton",
        description="Everyday comfort with a classic soft handfeel.",
        cost_factor=Decimal("1"),
    ),
    MaterialOption(
        id="organic",
        label="Organic Cotton",
        description="Premium organic cotton with a smoother, cooler touch.",
        cost_factor=Decimal("1.2"),
    ),
    MaterialOption(
        id="heavy",
        label="Heavyweight",
        description="Thicker fabric with structure for an elevated streetwear fit.",
        cost_factor=Decimal("1.35"),
    ),
    MaterialOption(
        id="sport",
        label="Sport Dry",
        description="Lightweight, breathable blend for active days.",
        cost_factor=Decimal("1.15"),
    ),
]

STYLES: list[StyleOption] = [
    StyleOption(
        id="regular",
        label="Regular Fit",
        description="Classic fit that works for most body types.",
        cost_factor=Decimal("1"),
    ),
    StyleOption(
        id="oversized",
        label="Oversized",
        description="Relaxed shoulders and a drapey streetwear silhouette.",
        cost_factor=Decimal("1.1"),
    ),
    StyleOption(
        id="slim",
        label="Slim",
        description="Closer to the body for a sharp, modern look.",
        cost_factor=Decimal("1.05"),
    ),
    StyleOption(
        id="longsleeve",
        label="Long Sleeve",
        description="Extra coverage with ribbed cuffs for cooler days.",
        cost_factor=Decimal("1.15"),
    ),
]

COLORS: list[ColorOption] = [
    ColorOption(id="black", label="Night Black", hex="#020617"),
    ColorOption(id="white", label="Pure White", hex="#f9fafb"),
    ColorOption(id="cream", label="Soft Cream", hex="#f5f5dc"),
    ColorOption(id="navy", label="Midnight Navy", hex="#0f172a"),
    ColorOption(id="sage", label="Sage Green", hex="#a3b18a"),
    ColorOption(id="rose", label="Muted Rose", hex="#f4a3b4"),
]

SIZES: list[str] = ["XS", "S", "M", "L", "XL"]

DEFAULT_SIZE = "M"

READY_PRODUCTS: list[CatalogProduct] = [
    CatalogProduct(
        id="city-minimal",
        name="City Minimal Tee",
        description=(
            "Soft cotton regular-fit tee with a minimal chest print for everyday wear."
        ),
        material_id="cotton",
        style_id="regular",
        base_color_id="black",
        price=Decimal("22"),
        tags=["bestseller", "minimal"],
        image_url=(
            "https://images.pexels.com/photos/7691088/pexels-photo-7691088.jpeg"
            "?auto=compress&cs=tinysrgb&w=800"
        ),
    ),
    CatalogProduct(
        id="oversized-dream",
        name="Oversized Dream Tee",
        description=(
            "Heavyweight oversized tee designed to feel like your favorite hoodie "
            "without the bulk."
        ),
        material_id="heavy",
        style_id="oversized",
        base_color_id="cream",
        price=Decimal("32"),
        tags=["streetwear"],
        image_url=(
            "https://images.pexels.com/photos/6311579/pexels-photo-6311579.jpeg"
            "?auto=compress&cs=tinysrgb&w=800"
        ),
    ),
    CatalogProduct(
        id="sport-active",
        name="Sport Active Tee",
        description="Sport dry blend with breathable fabric and subtle reflective print.",
        material_id="sport",
        style_id="regular",
        base_color_id="navy",
        price=Decimal("28"),
        tags=["sport"],
        image_url=(
            "https://images.pexels.com/photos/8388463/pexels-photo-8388463.jpeg"
            "?auto=compress&cs=tinysrgb&w=800"
        ),
    ),
    CatalogProduct(
        id="organic-basic",
        name="Organic Everyday Tee",
        description=(
            "Organic cotton tee with a clean fit, perfect for daily wear or as a base "
            "for your own print."
        ),
        material_id="organic",
        style_id="regular",
        base_color_id="white",
        price=Decimal("26"),
        tags=["organic", "essential"],
        image_url=(
            "https://images.pexels.com/photos/8472676/pexels-photo-8472676.jpeg"
            "?auto=compress&cs=tinysrgb&w=800"
        ),
    ),
    CatalogProduct(
        id="sage-street",
        name="Sage Street Tee",
        description="Muted sage heavyweight tee inspired by modern streetwear palettes.",
        material_id="heavy",
        style_id="oversized",
        base_color_id="sage",
        price=Decimal("34"),
        tags=["streetwear", "limited"],
        image_url=(
            "https://images.pexels.com/photos/7671166/pexels-photo-7671166.jpeg"
            "?auto=compress&cs=tinysrgb&w=800"
        ),
    ),
    CatalogProduct(
        id="rose-drop",
        name="Rose Drop Tee",
        description=(
            "Soft cotton tee in a muted rose shade, designed to stand out without "
            "shouting."
        ),
        material_id="cotton",
        style_id="slim",
        base_color_id="rose",
        price=Decimal("24"),
        tags=["minimal", "color-pop"],
        image_url=(
            "https://images.pexels.com/photos/7691062/pexels-photo-7691062.jpeg"
            "?auto=compress&cs=tinysrgb&w=800"
        ),
    ),
    CatalogProduct(
        id="midnight-long",
        name="Midnight Long Sleeve",
        description=(
            "Long sleeve navy tee with a premium finish – ideal for cooler evenings."
        ),
        material_id="organic",
        style_id="longsleeve",
        base_color_id="navy",
        price=Decimal("30"),
        tags=["long-sleeve", "premium"],
        image_url=(
            "https://images.pexels.com/photos/6311577/pexels-photo-6311577.jpeg"
            "?auto=compress&cs=tinysrgb&w=800"
        ),
    ),
]

# Base price of a blank tee before material, style and design adjustments.
BASE_PRICE = Decimal("18")

DESIGN_MULTIPLIERS: dict[str, Decimal] = {
    "simple": Decimal("1"),
    "medium": Decimal("1.15"),
    "complex": Decimal("1.3"),
}

MATERIALS_BY_ID = {m.id: m for m in MATERIALS}
STYLES_BY_ID = {s.id: s for s in STYLES}
COLORS_BY_ID = {c.id: c for c in COLORS}
READY_PRODUCTS_BY_ID = {p.id: p for p in READY_PRODUCTS}


def get_material(material_id: str) -> MaterialOption:
    return MATERIALS_BY_ID.get(material_id, MATERIALS[0])


def get_style(style_id: str) -> StyleOption:
    return STYLES_BY_ID.get(style_id, STYLES[0])


def get_color(color_id: str) -> ColorOption:
    return COLORS_BY_ID.get(color_id, COLORS[0])


def normalize_size(size: str | None) -> str:
    if size and size.upper() in SIZES:
        return size.upper()
    return DEFAULT_SIZE


def design_complexity_for(element_count: int) -> DesignComplexity:
    """Complexity tier from the number of design elements on the canvas.

    Same thresholds the builder used: nothing is simple, one element is medium,
    more than one is complex.
    """
    if element_count <= 0:
        return "simple"
    if element_count == 1:
        return "medium"
    return "complex"


def calculate_custom_price(
    *,
    material_id: str,
    style_id: str,
    design_complexity: DesignComplexity = "simple",
    quantity: int = 1,
) -> Decimal:
    """Unit price for a custom tee, rounded to cents.

    Port of `calculateCustomPrice`: material and style cost factors are applied
    against the base price, multiplied by a design complexity factor, then
    discounted 5% at 5+ units and 10% at 10+ units.
    """
    material = get_material(material_id)
    style = get_style(style_id)
    quantity = max(1, int(quantity or 1))

    material_cost = BASE_PRICE * (material.cost_factor - 1)
    style_cost = BASE_PRICE * (style.cost_factor - 1)

    multiplier = DESIGN_MULTIPLIERS.get(design_complexity, Decimal("1"))
    unit_price = (BASE_PRICE + material_cost + style_cost) * multiplier

    if 5 <= quantity < 10:
        unit_price *= Decimal("0.95")
    elif quantity >= 10:
        unit_price *= Decimal("0.9")

    return unit_price.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def catalog_as_dicts() -> list[dict]:
    """Catalog serialized for templates and the builder's JS payload."""
    return [
        {
            "id": p.id,
            "name": p.name,
            "description": p.description,
            "price": float(p.price),
            "imageUrl": p.image_url,
            "materialId": p.material_id,
            "styleId": p.style_id,
            "baseColorId": p.base_color_id,
            "tags": p.tags,
        }
        for p in READY_PRODUCTS
    ]
