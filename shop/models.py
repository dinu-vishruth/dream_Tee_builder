from decimal import Decimal

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.text import slugify

from . import catalog


class Product(models.Model):
    """A ready-made tee. Replaces the Prisma `Product` model."""

    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image_url = models.URLField(max_length=1000, blank=True, null=True)
    is_active = models.BooleanField(default=True)

    # Kept from the catalog so the shop can show fit/fabric detail and the
    # builder can preload a ready design.
    material_id = models.CharField(max_length=64, blank=True, null=True)
    style_id = models.CharField(max_length=64, blank=True, null=True)
    base_color_id = models.CharField(max_length=64, blank=True, null=True)
    tags = models.JSONField(default=list, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["name"]), models.Index(fields=["is_active"])]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name) or "product"
            slug = base
            counter = 2
            while Product.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        return reverse("shop:product_detail", args=[self.slug])

    @property
    def material(self):
        return catalog.get_material(self.material_id) if self.material_id else None

    @property
    def style(self):
        return catalog.get_style(self.style_id) if self.style_id else None

    @property
    def color(self):
        return catalog.get_color(self.base_color_id or "black")

    @property
    def available_sizes(self) -> list[str]:
        return catalog.SIZES


class CustomDesign(models.Model):
    """A tee designed in the builder. Replaces Prisma `CustomDesign`.

    `design_data` holds the canvas elements as JSON (text and image layers with
    position, size, rotation and styling) and `image_url` the rendered preview.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="custom_designs",
        blank=True,
        null=True,
    )
    name = models.CharField(max_length=255, default="Custom Dream Tee")
    material_id = models.CharField(max_length=64, default="cotton")
    style_id = models.CharField(max_length=64, default="regular")
    color_id = models.CharField(max_length=64, default="black")
    size = models.CharField(max_length=16, default=catalog.DEFAULT_SIZE)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    design_data = models.JSONField(default=dict, blank=True)
    preview_image = models.TextField(blank=True, null=True)
    view_side = models.CharField(max_length=8, default="front")
    notes = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["user"])]

    def __str__(self) -> str:
        return f"{self.name} ({self.material_id}/{self.style_id}/{self.color_id})"

    @property
    def material(self):
        return catalog.get_material(self.material_id)

    @property
    def style(self):
        return catalog.get_style(self.style_id)

    @property
    def color(self):
        return catalog.get_color(self.color_id)

    @property
    def element_count(self) -> int:
        data = self.design_data or {}
        elements = data.get("elements") if isinstance(data, dict) else None
        return len(elements) if isinstance(elements, list) else 0

    @property
    def summary(self) -> str:
        return (
            f"{self.material.label} · {self.style.label} · "
            f"{self.color.label} · Size {self.size}"
        )

    def recalculate_unit_price(self) -> Decimal:
        """Reprice from the stored options so the client can't set the price."""
        self.unit_price = catalog.calculate_custom_price(
            material_id=self.material_id,
            style_id=self.style_id,
            design_complexity=catalog.design_complexity_for(self.element_count),
            quantity=self.quantity,
        )
        return self.unit_price


class CartItem(models.Model):
    """A line in a user's cart. Replaces Prisma `CartItem`.

    The original app kept the cart in browser state (zustand) and only had an
    unused API for it; here it is persisted per user, with anonymous carts held
    in the session and merged on login.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="cart_items",
        blank=True,
        null=True,
    )
    session_key = models.CharField(max_length=64, blank=True, null=True, db_index=True)
    product = models.ForeignKey(
        Product, on_delete=models.SET_NULL, blank=True, null=True, related_name="cart_items"
    )
    custom_design = models.ForeignKey(
        CustomDesign,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name="cart_items",
    )
    name = models.CharField(max_length=255)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    size = models.CharField(max_length=16, blank=True, null=True)
    color = models.CharField(max_length=64, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user"]),
            models.Index(fields=["session_key"]),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(user__isnull=False) | models.Q(session_key__isnull=False),
                name="cartitem_owner_required",
            )
        ]

    def __str__(self) -> str:
        return f"{self.name} x{self.quantity}"

    @property
    def is_custom(self) -> bool:
        return self.custom_design_id is not None

    @property
    def line_total(self) -> Decimal:
        return (self.unit_price or Decimal("0")) * self.quantity

    @property
    def thumbnail_color(self) -> str:
        """Hex swatch shown in the cart, as `thumbnailColor` did before."""
        if self.color and self.color.startswith("#"):
            return self.color
        if self.custom_design_id:
            return self.custom_design.color.hex
        if self.color:
            return catalog.get_color(self.color).hex
        if self.product_id and self.product.base_color_id:
            return self.product.color.hex
        return catalog.get_color("black").hex

    @property
    def preview_image(self) -> str | None:
        if self.custom_design_id and self.custom_design.preview_image:
            return self.custom_design.preview_image
        if self.product_id:
            return self.product.image_url
        return None
