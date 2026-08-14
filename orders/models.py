import secrets
from decimal import Decimal

from django.conf import settings
from django.db import models
from django.urls import reverse

from shop.models import CustomDesign, Product


class Order(models.Model):
    """A placed order. Replaces the Prisma `Order` model.

    Shipping fields, statuses and payment methods match the old schema so
    existing data maps across one-to-one.
    """

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        PROCESSING = "PROCESSING", "Processing"
        PRINTED = "PRINTED", "Printed"
        SHIPPED = "SHIPPED", "Shipped"
        DELIVERED = "DELIVERED", "Delivered"
        CANCELLED = "CANCELLED", "Cancelled"

    class PaymentMethod(models.TextChoices):
        CASH_ON_DELIVERY = "CASH_ON_DELIVERY", "Cash on delivery"
        ONLINE_PAYMENT = "ONLINE_PAYMENT", "Pay online"

    # Statuses that no longer move forward.
    TERMINAL_STATUSES = {Status.DELIVERED, Status.CANCELLED}

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders"
    )
    reference = models.CharField(max_length=32, unique=True, blank=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=24, choices=Status.choices, default=Status.PENDING)
    payment_method = models.CharField(max_length=24, choices=PaymentMethod.choices)

    shipping_name = models.CharField(max_length=255)
    shipping_email = models.EmailField()
    shipping_phone = models.CharField(max_length=64, blank=True, null=True)
    shipping_address = models.TextField()
    shipping_city = models.CharField(max_length=128)
    shipping_state = models.CharField(max_length=128, blank=True, null=True)
    shipping_zip = models.CharField(max_length=32)
    shipping_country = models.CharField(max_length=64, default="US")
    tracking_number = models.CharField(max_length=128, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user"]),
            models.Index(fields=["status"]),
            models.Index(fields=["reference"]),
        ]

    def __str__(self) -> str:
        return self.reference or f"Order {self.pk}"

    def save(self, *args, **kwargs):
        if not self.reference:
            self.reference = self._generate_reference()
        super().save(*args, **kwargs)

    @staticmethod
    def _generate_reference() -> str:
        """Human-friendly order reference, e.g. ORD-7F3A9C21."""
        for _ in range(10):
            candidate = f"ORD-{secrets.token_hex(4).upper()}"
            if not Order.objects.filter(reference=candidate).exists():
                return candidate
        return f"ORD-{secrets.token_hex(8).upper()}"

    def get_absolute_url(self) -> str:
        return reverse("orders:detail", args=[self.reference])

    @property
    def item_count(self) -> int:
        return sum(item.quantity for item in self.items.all())

    @property
    def item_summary(self) -> str:
        items = list(self.items.all())
        if not items:
            return "No items"
        first = f"{items[0].name} · {items[0].quantity} pcs"
        if len(items) == 1:
            return first
        return f"{first} + {len(items) - 1} more"

    @property
    def is_paid_on_delivery(self) -> bool:
        return self.payment_method == self.PaymentMethod.CASH_ON_DELIVERY

    @property
    def is_open(self) -> bool:
        return self.status not in self.TERMINAL_STATUSES

    @property
    def status_progress(self) -> int:
        """Rough completion percentage, for the tracking bar."""
        order = [
            self.Status.PENDING,
            self.Status.PROCESSING,
            self.Status.PRINTED,
            self.Status.SHIPPED,
            self.Status.DELIVERED,
        ]
        if self.status == self.Status.CANCELLED:
            return 100
        try:
            index = order.index(self.Status(self.status))
        except ValueError:
            return 0
        return int(round((index + 1) / len(order) * 100))

    def recalculate_total(self) -> Decimal:
        total = sum((item.line_total for item in self.items.all()), Decimal("0.00"))
        self.total_amount = total
        return total

    def add_tracking(self, status: str, message: str = "", location: str = "") -> "OrderTracking":
        return OrderTracking.objects.create(
            order=self, status=status, message=message or "", location=location or ""
        )


class OrderItem(models.Model):
    """A line in an order. Replaces Prisma `OrderItem`."""

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(
        Product, on_delete=models.SET_NULL, blank=True, null=True, related_name="order_items"
    )
    custom_design = models.ForeignKey(
        CustomDesign,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="order_items",
    )
    name = models.CharField(max_length=255)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    size = models.CharField(max_length=16, blank=True, null=True)
    color = models.CharField(max_length=64, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["pk"]
        indexes = [models.Index(fields=["order"])]

    def __str__(self) -> str:
        return f"{self.name} x{self.quantity}"

    @property
    def is_custom(self) -> bool:
        return self.custom_design_id is not None

    @property
    def line_total(self) -> Decimal:
        return (self.unit_price or Decimal("0")) * self.quantity

    @property
    def preview_image(self) -> str | None:
        if self.custom_design_id and self.custom_design.preview_image:
            return self.custom_design.preview_image
        if self.product_id:
            return self.product.image_url
        return None


class OrderTracking(models.Model):
    """A status update on an order. Replaces Prisma `OrderTracking`."""

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="tracking")
    status = models.CharField(max_length=24, choices=Order.Status.choices)
    message = models.TextField(blank=True)
    location = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["order"])]
        verbose_name_plural = "order tracking"

    def __str__(self) -> str:
        return f"{self.order_id}: {self.status}"
