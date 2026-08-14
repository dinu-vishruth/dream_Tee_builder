"""Checkout, order dashboard, tracking, cancel and reorder."""

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from shop.models import CartItem, CustomDesign, Product

from .models import Order, OrderItem, OrderTracking

User = get_user_model()


def checkout_payload(**overrides) -> dict:
    payload = {
        "shipping_name": "Ada Lovelace",
        "shipping_email": "ada@example.com",
        "shipping_address": "1 Analytical Way",
        "shipping_city": "London",
        "shipping_zip": "EC1A",
        "shipping_country": "GB",
        "payment_method": Order.PaymentMethod.CASH_ON_DELIVERY,
    }
    payload.update(overrides)
    return payload


class OrderModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="a@b.com", password="tulip9x42", name="Ada"
        )

    def _order(self, **kwargs):
        defaults = {
            "user": self.user,
            "total_amount": Decimal("40.00"),
            "payment_method": Order.PaymentMethod.CASH_ON_DELIVERY,
            "shipping_name": "Ada",
            "shipping_email": "a@b.com",
            "shipping_address": "1 Way",
            "shipping_city": "London",
            "shipping_zip": "EC1A",
        }
        defaults.update(kwargs)
        return Order.objects.create(**defaults)

    def test_reference_is_generated_and_unique(self):
        first = self._order()
        second = self._order()
        self.assertTrue(first.reference.startswith("ORD-"))
        self.assertNotEqual(first.reference, second.reference)

    def test_explicit_reference_is_kept(self):
        order = self._order(reference="ORD-FIXED01")
        self.assertEqual(order.reference, "ORD-FIXED01")

    def test_absolute_url_uses_the_reference(self):
        order = self._order()
        self.assertEqual(order.get_absolute_url(), f"/orders/{order.reference}/")

    def test_item_count_and_summary(self):
        order = self._order()
        order.items.create(name="Tee A", quantity=2, unit_price=Decimal("20.00"))
        order.items.create(name="Tee B", quantity=1, unit_price=Decimal("15.00"))
        self.assertEqual(order.item_count, 3)
        self.assertIn("Tee A", order.item_summary)
        self.assertIn("1 more", order.item_summary)

    def test_summary_of_an_empty_order(self):
        self.assertEqual(self._order().item_summary, "No items")

    def test_recalculate_total(self):
        order = self._order(total_amount=Decimal("0"))
        order.items.create(name="Tee", quantity=3, unit_price=Decimal("12.50"))
        self.assertEqual(order.recalculate_total(), Decimal("37.50"))

    def test_open_and_terminal_statuses(self):
        self.assertTrue(self._order(status=Order.Status.PENDING).is_open)
        self.assertTrue(self._order(status=Order.Status.SHIPPED).is_open)
        self.assertFalse(self._order(status=Order.Status.DELIVERED).is_open)
        self.assertFalse(self._order(status=Order.Status.CANCELLED).is_open)

    def test_status_progress(self):
        self.assertEqual(self._order(status=Order.Status.PENDING).status_progress, 20)
        self.assertEqual(self._order(status=Order.Status.SHIPPED).status_progress, 80)
        self.assertEqual(self._order(status=Order.Status.DELIVERED).status_progress, 100)
        self.assertEqual(self._order(status=Order.Status.CANCELLED).status_progress, 100)

    def test_payment_method_helper(self):
        self.assertTrue(self._order().is_paid_on_delivery)
        self.assertFalse(
            self._order(payment_method=Order.PaymentMethod.ONLINE_PAYMENT).is_paid_on_delivery
        )

    def test_add_tracking(self):
        order = self._order()
        entry = order.add_tracking(Order.Status.SHIPPED, "On the van", "Depot")
        self.assertEqual(entry.order, order)
        self.assertEqual(order.tracking.count(), 1)

    def test_order_item_line_total(self):
        item = OrderItem(name="Tee", quantity=3, unit_price=Decimal("19.99"))
        self.assertEqual(item.line_total, Decimal("59.97"))


class CheckoutTests(TestCase):
    def setUp(self):
        self.password = "tulip9x42"
        self.user = User.objects.create_user(
            email="a@b.com", password=self.password, name="Ada"
        )
        self.product = Product.objects.create(name="Checkout Tee", price=Decimal("20.00"))
        self.url = reverse("orders:checkout")

    def _login(self):
        self.client.login(username=self.user.email, password=self.password)

    def _fill_cart(self, quantity=2):
        CartItem.objects.create(
            user=self.user,
            product=self.product,
            name=self.product.name,
            quantity=quantity,
            unit_price=self.product.price,
            size="M",
        )

    def test_checkout_requires_login(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response["Location"])

    def test_empty_cart_bounces_to_the_cart_page(self):
        self._login()
        response = self.client.get(self.url)
        self.assertRedirects(response, reverse("shop:cart"))

    def test_form_is_prefilled_from_the_account(self):
        self._login()
        self._fill_cart()
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.user.email)

    def test_placing_an_order_creates_items_tracking_and_clears_the_cart(self):
        self._login()
        self._fill_cart(quantity=2)

        response = self.client.post(self.url, checkout_payload())

        order = Order.objects.get()
        self.assertRedirects(response, order.get_absolute_url())
        self.assertEqual(order.user, self.user)
        self.assertEqual(order.status, Order.Status.PENDING)
        self.assertEqual(order.total_amount, Decimal("40.00"))
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(order.items.get().quantity, 2)
        self.assertEqual(order.tracking.count(), 1)
        self.assertEqual(order.tracking.get().status, Order.Status.PENDING)
        self.assertEqual(CartItem.objects.filter(user=self.user).count(), 0)

    def test_total_comes_from_the_cart_not_the_post_body(self):
        """The old API trusted browser-sent prices; this one must not."""
        self._login()
        self._fill_cart(quantity=2)

        self.client.post(
            self.url, checkout_payload(total_amount="1.00", unit_price="0.01")
        )
        self.assertEqual(Order.objects.get().total_amount, Decimal("40.00"))

    def test_missing_required_fields_are_rejected(self):
        self._login()
        self._fill_cart()
        response = self.client.post(self.url, checkout_payload(shipping_city=""))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Order.objects.exists())
        self.assertEqual(CartItem.objects.filter(user=self.user).count(), 1)

    def test_invalid_payment_method_is_rejected(self):
        self._login()
        self._fill_cart()
        response = self.client.post(self.url, checkout_payload(payment_method="BITCOIN"))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Order.objects.exists())

    def test_optional_fields_may_be_blank(self):
        self._login()
        self._fill_cart()
        response = self.client.post(
            self.url,
            checkout_payload(shipping_phone="", shipping_state="", notes=""),
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Order.objects.exists())

    def test_a_custom_design_line_survives_into_the_order(self):
        self._login()
        design = CustomDesign.objects.create(
            user=self.user, name="My Tee", unit_price=Decimal("18.00")
        )
        CartItem.objects.create(
            user=self.user,
            custom_design=design,
            name=design.name,
            quantity=1,
            unit_price=design.unit_price,
        )
        self.client.post(self.url, checkout_payload())

        item = Order.objects.get().items.get()
        self.assertEqual(item.custom_design, design)
        self.assertTrue(item.is_custom)

    def test_online_payment_is_accepted(self):
        self._login()
        self._fill_cart()
        self.client.post(
            self.url,
            checkout_payload(payment_method=Order.PaymentMethod.ONLINE_PAYMENT),
        )
        self.assertEqual(
            Order.objects.get().payment_method, Order.PaymentMethod.ONLINE_PAYMENT
        )


class OrderViewTests(TestCase):
    def setUp(self):
        self.password = "tulip9x42"
        self.user = User.objects.create_user(
            email="a@b.com", password=self.password, name="Ada"
        )
        self.other = User.objects.create_user(
            email="other@b.com", password=self.password, name="Other"
        )
        self.product = Product.objects.create(name="Order Tee", price=Decimal("20.00"))
        self.order = Order.objects.create(
            user=self.user,
            total_amount=Decimal("20.00"),
            payment_method=Order.PaymentMethod.CASH_ON_DELIVERY,
            shipping_name="Ada",
            shipping_email="a@b.com",
            shipping_address="1 Way",
            shipping_city="London",
            shipping_zip="EC1A",
        )
        self.order.items.create(
            product=self.product, name="Order Tee", quantity=1, unit_price=Decimal("20.00")
        )
        self.order.add_tracking(Order.Status.PENDING, "Order placed successfully")
        self.client.login(username=self.user.email, password=self.password)

    def test_dashboard_lists_your_orders(self):
        response = self.client.get(reverse("orders:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.order.reference)
        self.assertEqual(response.context["open_count"], 1)

    def test_dashboard_hides_other_peoples_orders(self):
        theirs = Order.objects.create(
            user=self.other,
            total_amount=Decimal("5.00"),
            payment_method=Order.PaymentMethod.CASH_ON_DELIVERY,
            shipping_name="Other",
            shipping_email="other@b.com",
            shipping_address="2 Way",
            shipping_city="Leeds",
            shipping_zip="LS1",
        )
        response = self.client.get(reverse("orders:dashboard"))
        self.assertNotContains(response, theirs.reference)

    def test_dashboard_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse("orders:dashboard"))
        self.assertEqual(response.status_code, 302)

    def test_detail_shows_the_tracking_timeline(self):
        response = self.client.get(self.order.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Order placed")
        steps = response.context["status_steps"]
        self.assertEqual(len(steps), 5)
        self.assertTrue(steps[0]["done"])
        self.assertTrue(steps[0]["current"])
        self.assertFalse(steps[1]["done"])

    def test_timeline_marks_everything_up_to_the_current_status(self):
        self.order.status = Order.Status.SHIPPED
        self.order.save(update_fields=["status"])
        steps = self.client.get(self.order.get_absolute_url()).context["status_steps"]
        self.assertEqual([s["done"] for s in steps], [True, True, True, True, False])

    def test_cancelled_timeline_collapses_to_two_steps(self):
        self.order.status = Order.Status.CANCELLED
        self.order.save(update_fields=["status"])
        steps = self.client.get(self.order.get_absolute_url()).context["status_steps"]
        self.assertEqual(len(steps), 2)
        self.assertEqual(steps[1]["status"], Order.Status.CANCELLED)

    def test_cannot_view_someone_elses_order(self):
        theirs = Order.objects.create(
            user=self.other,
            total_amount=Decimal("5.00"),
            payment_method=Order.PaymentMethod.CASH_ON_DELIVERY,
            shipping_name="Other",
            shipping_email="other@b.com",
            shipping_address="2 Way",
            shipping_city="Leeds",
            shipping_zip="LS1",
        )
        self.assertEqual(self.client.get(theirs.get_absolute_url()).status_code, 404)

    def test_unknown_reference_is_404(self):
        self.assertEqual(self.client.get("/orders/ORD-NOPE/").status_code, 404)


class CancelOrderTests(TestCase):
    def setUp(self):
        self.password = "tulip9x42"
        self.user = User.objects.create_user(
            email="a@b.com", password=self.password, name="Ada"
        )
        self.order = Order.objects.create(
            user=self.user,
            total_amount=Decimal("20.00"),
            payment_method=Order.PaymentMethod.CASH_ON_DELIVERY,
            shipping_name="Ada",
            shipping_email="a@b.com",
            shipping_address="1 Way",
            shipping_city="London",
            shipping_zip="EC1A",
        )
        self.client.login(username=self.user.email, password=self.password)
        self.url = reverse("orders:cancel", args=[self.order.reference])

    def test_pending_order_can_be_cancelled(self):
        self.client.post(self.url)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, Order.Status.CANCELLED)
        self.assertTrue(
            self.order.tracking.filter(status=Order.Status.CANCELLED).exists()
        )

    def test_shipped_order_cannot_be_cancelled(self):
        self.order.status = Order.Status.SHIPPED
        self.order.save(update_fields=["status"])
        self.client.post(self.url)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, Order.Status.SHIPPED)

    def test_cancel_requires_post(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)


class ReorderTests(TestCase):
    def setUp(self):
        self.password = "tulip9x42"
        self.user = User.objects.create_user(
            email="a@b.com", password=self.password, name="Ada"
        )
        self.product = Product.objects.create(name="Reorder Tee", price=Decimal("20.00"))
        self.order = Order.objects.create(
            user=self.user,
            total_amount=Decimal("40.00"),
            payment_method=Order.PaymentMethod.CASH_ON_DELIVERY,
            shipping_name="Ada",
            shipping_email="a@b.com",
            shipping_address="1 Way",
            shipping_city="London",
            shipping_zip="EC1A",
        )
        self.client.login(username=self.user.email, password=self.password)
        self.url = reverse("orders:reorder", args=[self.order.reference])

    def test_reorder_puts_the_lines_back_in_the_cart(self):
        self.order.items.create(
            product=self.product,
            name="Reorder Tee",
            quantity=2,
            unit_price=Decimal("20.00"),
            size="L",
        )
        response = self.client.post(self.url)
        self.assertRedirects(response, reverse("shop:cart"))

        item = CartItem.objects.get(user=self.user)
        self.assertEqual(item.product, self.product)
        self.assertEqual(item.quantity, 2)
        self.assertEqual(item.size, "L")

    def test_lines_whose_product_is_gone_are_skipped(self):
        self.order.items.create(
            name="Deleted Tee", quantity=1, unit_price=Decimal("20.00")
        )
        response = self.client.post(self.url)
        self.assertRedirects(response, self.order.get_absolute_url())
        self.assertEqual(CartItem.objects.count(), 0)

    def test_reorder_requires_post(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)


class OrderTrackingModelTests(TestCase):
    def test_tracking_is_newest_first(self):
        user = User.objects.create_user(email="a@b.com", password="tulip9x42", name="Ada")
        order = Order.objects.create(
            user=user,
            total_amount=Decimal("20.00"),
            payment_method=Order.PaymentMethod.CASH_ON_DELIVERY,
            shipping_name="Ada",
            shipping_email="a@b.com",
            shipping_address="1 Way",
            shipping_city="London",
            shipping_zip="EC1A",
        )
        order.add_tracking(Order.Status.PENDING, "Placed")
        order.add_tracking(Order.Status.SHIPPED, "Shipped")
        self.assertEqual(
            [entry.status for entry in order.tracking.all()],
            [Order.Status.SHIPPED, Order.Status.PENDING],
        )
        self.assertEqual(OrderTracking.objects.count(), 2)
