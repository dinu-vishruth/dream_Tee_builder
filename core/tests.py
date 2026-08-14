"""Home page, the staff admin panel and the JSON API."""

import json
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from orders.models import Order
from shop import catalog
from shop.models import CartItem, CustomDesign, Product

User = get_user_model()

PASSWORD = "tulip9x42"


def make_order(user, **kwargs):
    defaults = {
        "user": user,
        "total_amount": Decimal("20.00"),
        "payment_method": Order.PaymentMethod.CASH_ON_DELIVERY,
        "shipping_name": "Ada",
        "shipping_email": "a@b.com",
        "shipping_address": "1 Way",
        "shipping_city": "London",
        "shipping_zip": "EC1A",
    }
    defaults.update(kwargs)
    return Order.objects.create(**defaults)


class HomePageTests(TestCase):
    def test_home_renders(self):
        response = self.client.get(reverse("core:home"))
        self.assertEqual(response.status_code, 200)

    def test_home_links_to_the_studio(self):
        response = self.client.get(reverse("core:home"))
        self.assertContains(response, reverse("builder:index"))


class AdminAccessTests(TestCase):
    """Every panel view must be gated on the ADMIN role."""

    def setUp(self):
        self.customer = User.objects.create_user(
            email="user@b.com", password=PASSWORD, name="User"
        )
        self.admin = User.objects.create_user(
            email="admin@b.com", password=PASSWORD, name="Admin", role=User.Role.ADMIN
        )
        self.product = Product.objects.create(name="Panel Tee", price=Decimal("20.00"))
        self.order = make_order(self.customer)

    def _urls(self):
        return [
            reverse("store_admin:dashboard"),
            reverse("store_admin:products"),
            reverse("store_admin:product_create"),
            reverse("store_admin:product_edit", args=[self.product.pk]),
            reverse("store_admin:orders"),
            reverse("store_admin:order_manage", args=[self.order.reference]),
        ]

    def test_anonymous_visitors_are_sent_to_login(self):
        for url in self._urls():
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 302)
                self.assertIn(reverse("accounts:login"), response["Location"])

    def test_ordinary_customers_get_403(self):
        self.client.login(username=self.customer.email, password=PASSWORD)
        for url in self._urls():
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)

    def test_admins_get_in(self):
        self.client.login(username=self.admin.email, password=PASSWORD)
        for url in self._urls():
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_superusers_count_as_admins(self):
        User.objects.create_superuser(email="root@b.com", password=PASSWORD, name="Root")
        self.client.login(username="root@b.com", password=PASSWORD)
        self.assertEqual(self.client.get(reverse("store_admin:dashboard")).status_code, 200)

    def test_admin_role_implies_staff(self):
        self.assertTrue(self.admin.is_staff)
        self.assertTrue(self.admin.is_admin)
        self.assertFalse(self.customer.is_admin)


class AdminPanelTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            email="admin@b.com", password=PASSWORD, name="Admin", role=User.Role.ADMIN
        )
        self.client.login(username=self.admin.email, password=PASSWORD)

    def test_dashboard_counts(self):
        Product.objects.create(name="A", price=Decimal("10"))
        Product.objects.create(name="B", price=Decimal("10"), is_active=False)
        make_order(self.admin, total_amount=Decimal("30.00"))
        make_order(self.admin, total_amount=Decimal("10.00"), status=Order.Status.CANCELLED)

        context = self.client.get(reverse("store_admin:dashboard")).context
        self.assertEqual(context["product_count"], 2)
        self.assertEqual(context["active_product_count"], 1)
        self.assertEqual(context["order_count"], 2)
        self.assertEqual(context["pending_count"], 1)
        # Cancelled orders are excluded from revenue.
        self.assertEqual(context["revenue"], Decimal("30.00"))

    def test_product_list_falls_back_to_the_catalog_when_empty(self):
        context = self.client.get(reverse("store_admin:products")).context
        self.assertEqual(len(context["fallback_products"]), len(catalog.READY_PRODUCTS))

    def test_create_a_product(self):
        response = self.client.post(
            reverse("store_admin:product_create"),
            {
                "name": "New Tee",
                "description": "Fresh",
                "price": "29.99",
                "image_url": "",
                "material_id": "organic",
                "style_id": "slim",
                "base_color_id": "navy",
                "is_active": "on",
            },
        )
        self.assertRedirects(response, reverse("store_admin:products"))
        product = Product.objects.get(name="New Tee")
        self.assertEqual(product.price, Decimal("29.99"))
        self.assertEqual(product.material_id, "organic")
        self.assertEqual(product.slug, "new-tee")

    def test_zero_price_is_rejected(self):
        response = self.client.post(
            reverse("store_admin:product_create"), {"name": "Free Tee", "price": "0"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Price must be greater than zero.")
        self.assertFalse(Product.objects.filter(name="Free Tee").exists())

    def test_invalid_option_ids_are_rejected(self):
        response = self.client.post(
            reverse("store_admin:product_create"),
            {"name": "Odd Tee", "price": "20", "material_id": "unobtainium"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Product.objects.filter(name="Odd Tee").exists())

    def test_edit_a_product(self):
        product = Product.objects.create(name="Old Name", price=Decimal("20.00"))
        self.client.post(
            reverse("store_admin:product_edit", args=[product.pk]),
            {"name": "New Name", "price": "25.00", "is_active": "on"},
        )
        product.refresh_from_db()
        self.assertEqual(product.name, "New Name")
        self.assertEqual(product.price, Decimal("25.00"))

    def test_delete_a_product(self):
        product = Product.objects.create(name="Doomed", price=Decimal("20.00"))
        response = self.client.post(
            reverse("store_admin:product_delete", args=[product.pk])
        )
        self.assertRedirects(response, reverse("store_admin:products"))
        self.assertFalse(Product.objects.filter(pk=product.pk).exists())

    def test_delete_requires_post(self):
        product = Product.objects.create(name="Safe", price=Decimal("20.00"))
        self.assertEqual(
            self.client.get(reverse("store_admin:product_delete", args=[product.pk])).status_code,
            405,
        )

    def test_catalog_sync_creates_then_updates(self):
        response = self.client.post(reverse("store_admin:product_sync"))
        self.assertRedirects(response, reverse("store_admin:products"))
        self.assertEqual(Product.objects.count(), len(catalog.READY_PRODUCTS))

        # Running it again must not duplicate anything.
        self.client.post(reverse("store_admin:product_sync"))
        self.assertEqual(Product.objects.count(), len(catalog.READY_PRODUCTS))

    def test_sync_requires_post(self):
        self.assertEqual(self.client.get(reverse("store_admin:product_sync")).status_code, 405)

    def test_order_list_filters_by_status(self):
        make_order(self.admin, status=Order.Status.PENDING)
        shipped = make_order(self.admin, status=Order.Status.SHIPPED)

        url = reverse("store_admin:orders")
        self.assertEqual(len(self.client.get(url).context["orders"]), 2)

        filtered = self.client.get(f"{url}?status={Order.Status.SHIPPED}").context["orders"]
        self.assertEqual([o.pk for o in filtered], [shipped.pk])

    def test_bogus_status_filter_is_ignored(self):
        make_order(self.admin)
        response = self.client.get(f"{reverse('store_admin:orders')}?status=NONSENSE")
        self.assertEqual(len(response.context["orders"]), 1)

    def test_advancing_an_order_records_tracking(self):
        order = make_order(self.admin)
        self.client.post(
            reverse("store_admin:order_manage", args=[order.reference]),
            {
                "status": Order.Status.SHIPPED,
                "message": "Left the depot",
                "location": "Leeds",
                "tracking_number": "TRK123",
            },
        )
        order.refresh_from_db()
        self.assertEqual(order.status, Order.Status.SHIPPED)
        self.assertEqual(order.tracking_number, "TRK123")

        entry = order.tracking.first()
        self.assertEqual(entry.status, Order.Status.SHIPPED)
        self.assertEqual(entry.message, "Left the depot")
        self.assertEqual(entry.location, "Leeds")

    def test_status_update_without_a_message_gets_a_default_one(self):
        order = make_order(self.admin)
        self.client.post(
            reverse("store_admin:order_manage", args=[order.reference]),
            {"status": Order.Status.PROCESSING},
        )
        self.assertTrue(order.tracking.first().message)

    def test_unknown_order_is_404(self):
        self.assertEqual(
            self.client.get(reverse("store_admin:order_manage", args=["ORD-NOPE"])).status_code,
            404,
        )


class ApiAuthTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="a@b.com", password=PASSWORD, name="Ada")

    def _post(self, url, payload):
        response = self.client.post(
            url, data=json.dumps(payload), content_type="application/json"
        )
        return response, json.loads(response.content)

    def test_session_is_401_when_signed_out(self):
        response = self.client.get(reverse("api:session"))
        self.assertEqual(response.status_code, 401)
        self.assertFalse(json.loads(response.content)["authenticated"])

    def test_session_returns_the_user_when_signed_in(self):
        self.client.login(username=self.user.email, password=PASSWORD)
        data = json.loads(self.client.get(reverse("api:session")).content)
        self.assertTrue(data["authenticated"])
        self.assertEqual(data["user"]["email"], "a@b.com")
        self.assertNotIn("password", data["user"])

    def test_login_and_logout(self):
        response, data = self._post(
            reverse("api:login"), {"email": "a@b.com", "password": PASSWORD}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["user"]["name"], "Ada")
        self.assertIn("_auth_user_id", self.client.session)

        self.client.post(reverse("api:logout"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_with_bad_credentials_is_401(self):
        response, data = self._post(
            reverse("api:login"), {"email": "a@b.com", "password": "wrong"}
        )
        self.assertEqual(response.status_code, 401)
        self.assertEqual(data["error"], "Invalid email or password")

    def test_login_requires_both_fields(self):
        response, _ = self._post(reverse("api:login"), {"email": "a@b.com"})
        self.assertEqual(response.status_code, 400)

    def test_api_login_claims_the_session_cart(self):
        product = Product.objects.create(name="Api Tee", price=Decimal("20.00"))
        self.client.post(reverse("shop:add_ready_product", args=[product.pk]), {"size": "M"})
        self.assertEqual(CartItem.objects.filter(user__isnull=True).count(), 1)

        self._post(reverse("api:login"), {"email": "a@b.com", "password": PASSWORD})
        self.assertEqual(CartItem.objects.filter(user=self.user).count(), 1)

    def test_signup(self):
        response, data = self._post(
            reverse("api:signup"),
            {"email": "new@b.com", "password": PASSWORD, "name": "New"},
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(data["user"]["email"], "new@b.com")
        self.assertTrue(User.objects.filter(email="new@b.com").exists())

    def test_signup_rejects_a_duplicate_email(self):
        response, data = self._post(
            reverse("api:signup"), {"email": "a@b.com", "password": PASSWORD, "name": "Dup"}
        )
        self.assertEqual(response.status_code, 409)
        self.assertEqual(data["error"], "User with this email already exists")

    def test_signup_enforces_the_six_character_minimum(self):
        response, _ = self._post(
            reverse("api:signup"), {"email": "s@b.com", "password": "abc", "name": "Short"}
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(User.objects.filter(email="s@b.com").exists())

    def test_auth_endpoints_reject_get(self):
        for name in ("api:login", "api:logout", "api:signup"):
            with self.subTest(endpoint=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 405)


class ApiProductTests(TestCase):
    def setUp(self):
        self.customer = User.objects.create_user(
            email="user@b.com", password=PASSWORD, name="User"
        )
        self.admin = User.objects.create_user(
            email="admin@b.com", password=PASSWORD, name="Admin", role=User.Role.ADMIN
        )
        self.product = Product.objects.create(name="Api Tee", price=Decimal("20.00"))

    def test_products_are_public(self):
        data = json.loads(self.client.get(reverse("api:products")).content)
        self.assertEqual(len(data["products"]), 1)
        self.assertEqual(data["products"][0]["name"], "Api Tee")
        self.assertEqual(data["products"][0]["price"], "20.00")

    def test_active_filter(self):
        Product.objects.create(name="Hidden", price=Decimal("10"), is_active=False)
        url = reverse("api:products")
        self.assertEqual(len(json.loads(self.client.get(url).content)["products"]), 2)
        self.assertEqual(
            len(json.loads(self.client.get(f"{url}?active=1").content)["products"]), 1
        )

    def test_product_detail_and_404(self):
        data = json.loads(
            self.client.get(reverse("api:product_detail", args=[self.product.pk])).content
        )
        self.assertEqual(data["product"]["id"], self.product.pk)
        self.assertEqual(
            self.client.get(reverse("api:product_detail", args=[9999])).status_code, 404
        )

    def test_by_name_lookup(self):
        url = reverse("api:product_by_name")
        data = json.loads(self.client.get(f"{url}?name=api").content)
        self.assertEqual(data["product"]["id"], self.product.pk)

        data = json.loads(self.client.get(f"{url}?name=ghost").content)
        self.assertIsNone(data["product"])

        self.assertEqual(self.client.get(url).status_code, 400)

    def test_creating_a_product_requires_an_admin(self):
        url = reverse("api:products")
        payload = json.dumps({"name": "Sneaky", "price": "10.00"})

        response = self.client.post(url, data=payload, content_type="application/json")
        self.assertEqual(response.status_code, 401)

        self.client.login(username=self.customer.email, password=PASSWORD)
        response = self.client.post(url, data=payload, content_type="application/json")
        self.assertEqual(response.status_code, 401)
        self.assertFalse(Product.objects.filter(name="Sneaky").exists())

    def test_admin_can_create_a_product(self):
        self.client.login(username=self.admin.email, password=PASSWORD)
        response = self.client.post(
            reverse("api:products"),
            data=json.dumps({"name": "Admin Tee", "price": "31.50"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Product.objects.get(name="Admin Tee").price, Decimal("31.50"))

    def test_create_validates_name_and_price(self):
        self.client.login(username=self.admin.email, password=PASSWORD)
        response = self.client.post(
            reverse("api:products"),
            data=json.dumps({"name": "", "price": "nope"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)

    def test_admin_can_patch_and_delete(self):
        self.client.login(username=self.admin.email, password=PASSWORD)
        url = reverse("api:product_detail", args=[self.product.pk])

        self.client.patch(
            url, data=json.dumps({"price": "22.00", "isActive": False}),
            content_type="application/json",
        )
        self.product.refresh_from_db()
        self.assertEqual(self.product.price, Decimal("22.00"))
        self.assertFalse(self.product.is_active)

        self.client.delete(url)
        self.assertFalse(Product.objects.filter(pk=self.product.pk).exists())

    def test_non_admin_cannot_delete(self):
        self.client.login(username=self.customer.email, password=PASSWORD)
        response = self.client.delete(reverse("api:product_detail", args=[self.product.pk]))
        self.assertEqual(response.status_code, 401)
        self.assertTrue(Product.objects.filter(pk=self.product.pk).exists())

    def test_sync_requires_an_admin_and_is_idempotent(self):
        url = reverse("api:products_sync")
        self.assertEqual(self.client.post(url).status_code, 401)

        self.client.login(username=self.admin.email, password=PASSWORD)
        response = self.client.post(url)
        self.assertEqual(response.status_code, 200)
        self.client.post(url)
        # The pre-existing "Api Tee" plus one row per catalog entry.
        self.assertEqual(Product.objects.count(), len(catalog.READY_PRODUCTS) + 1)


class ApiCartTests(TestCase):
    url = reverse("api:cart")

    def setUp(self):
        self.user = User.objects.create_user(email="a@b.com", password=PASSWORD, name="Ada")
        self.product = Product.objects.create(name="Cart Tee", price=Decimal("20.00"))

    def _post(self, payload):
        response = self.client.post(
            self.url, data=json.dumps(payload), content_type="application/json"
        )
        return response, json.loads(response.content)

    def test_empty_cart(self):
        data = json.loads(self.client.get(self.url).content)
        self.assertEqual(data["items"], [])
        self.assertEqual(data["count"], 0)
        self.assertEqual(data["subtotal"], "0.00")

    def test_anonymous_visitors_get_a_session_cart_instead_of_401(self):
        response, data = self._post({"productId": self.product.pk, "quantity": 2})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(data["item"]["quantity"], 2)

        totals = json.loads(self.client.get(self.url).content)
        self.assertEqual(totals["count"], 2)
        self.assertEqual(totals["subtotal"], "40.00")

    def test_price_comes_from_the_product_not_the_request(self):
        _, data = self._post(
            {"productId": self.product.pk, "unitPrice": "0.01", "price": "0.01"}
        )
        self.assertEqual(data["item"]["unitPrice"], "20.00")

    def test_adding_requires_an_id(self):
        response, _ = self._post({"quantity": 1})
        self.assertEqual(response.status_code, 400)

    def test_unknown_ids_are_404(self):
        self.assertEqual(self._post({"productId": 9999})[0].status_code, 404)
        self.assertEqual(self._post({"customDesignId": 9999})[0].status_code, 404)

    def test_adding_a_design_reprices_it(self):
        design = CustomDesign.objects.create(
            material_id="cotton", style_id="regular", unit_price=Decimal("99.00")
        )
        _, data = self._post({"customDesignId": design.pk, "quantity": 10})
        self.assertEqual(data["item"]["unitPrice"], "16.20")

    def test_cannot_add_someone_elses_design(self):
        other = User.objects.create_user(email="other@b.com", password=PASSWORD, name="Other")
        design = CustomDesign.objects.create(user=other, unit_price=Decimal("18.00"))
        self.client.login(username=self.user.email, password=PASSWORD)
        self.assertEqual(self._post({"customDesignId": design.pk})[0].status_code, 404)

    def test_put_updates_the_quantity(self):
        _, created = self._post({"productId": self.product.pk})
        item_id = created["item"]["id"]

        response = self.client.put(
            self.url,
            data=json.dumps({"itemId": item_id, "quantity": 5}),
            content_type="application/json",
        )
        self.assertEqual(json.loads(response.content)["item"]["quantity"], 5)

    def test_put_with_zero_deletes_the_line(self):
        _, created = self._post({"productId": self.product.pk})
        response = self.client.put(
            self.url,
            data=json.dumps({"itemId": created["item"]["id"], "quantity": 0}),
            content_type="application/json",
        )
        self.assertTrue(json.loads(response.content)["deleted"])
        self.assertEqual(CartItem.objects.count(), 0)

    def test_put_validates_its_input(self):
        response = self.client.put(
            self.url, data=json.dumps({"quantity": 2}), content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)

    def test_delete_one_item_then_clear(self):
        _, first = self._post({"productId": self.product.pk, "size": "M"})
        self._post({"productId": self.product.pk, "size": "L"})

        self.client.delete(f"{self.url}?itemId={first['item']['id']}")
        self.assertEqual(CartItem.objects.count(), 1)

        self.client.delete(self.url)
        self.assertEqual(CartItem.objects.count(), 0)

    def test_deleting_an_unknown_item_is_404(self):
        self.assertEqual(self.client.delete(f"{self.url}?itemId=9999").status_code, 404)

    def test_cart_rejects_patch(self):
        self.assertEqual(self.client.patch(self.url).status_code, 405)


class ApiDesignTests(TestCase):
    url = reverse("api:designs")

    def setUp(self):
        self.user = User.objects.create_user(email="a@b.com", password=PASSWORD, name="Ada")

    def _post(self, payload):
        response = self.client.post(
            self.url, data=json.dumps(payload), content_type="application/json"
        )
        return response, json.loads(response.content)

    def test_listing_requires_login(self):
        self.assertEqual(self.client.get(self.url).status_code, 401)

    def test_saving_a_design_prices_it_server_side(self):
        self.client.login(username=self.user.email, password=PASSWORD)
        response, data = self._post(
            {
                "name": "Api Design",
                "materialId": "organic",
                "styleId": "oversized",
                "unitPrice": "0.01",
            }
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(data["design"]["unitPrice"], "23.40")

    def test_listing_only_shows_your_own(self):
        other = User.objects.create_user(email="other@b.com", password=PASSWORD, name="Other")
        CustomDesign.objects.create(user=other, name="Theirs", unit_price=Decimal("18.00"))
        CustomDesign.objects.create(user=self.user, name="Mine", unit_price=Decimal("18.00"))

        self.client.login(username=self.user.email, password=PASSWORD)
        data = json.loads(self.client.get(self.url).content)
        self.assertEqual([d["name"] for d in data["designs"]], ["Mine"])


class ApiOrderTests(TestCase):
    url = reverse("api:orders")

    def setUp(self):
        self.user = User.objects.create_user(email="a@b.com", password=PASSWORD, name="Ada")
        self.product = Product.objects.create(name="Order Tee", price=Decimal("20.00"))

    def _payload(self, **overrides):
        payload = {
            "shippingName": "Ada",
            "shippingEmail": "a@b.com",
            "shippingAddress": "1 Way",
            "shippingCity": "London",
            "shippingZip": "EC1A",
            "paymentMethod": Order.PaymentMethod.CASH_ON_DELIVERY,
        }
        payload.update(overrides)
        return payload

    def _post(self, payload):
        response = self.client.post(
            self.url, data=json.dumps(payload), content_type="application/json"
        )
        return response, json.loads(response.content)

    def _fill_cart(self, quantity=2):
        CartItem.objects.create(
            user=self.user,
            product=self.product,
            name=self.product.name,
            quantity=quantity,
            unit_price=self.product.price,
            size="M",
        )

    def test_orders_require_login(self):
        self.assertEqual(self.client.get(self.url).status_code, 401)
        self.assertEqual(self._post(self._payload())[0].status_code, 401)

    def test_creating_an_order_from_the_cart(self):
        self.client.login(username=self.user.email, password=PASSWORD)
        self._fill_cart(quantity=2)

        response, data = self._post(self._payload())
        self.assertEqual(response.status_code, 201)
        self.assertEqual(data["order"]["totalAmount"], "40.00")
        self.assertEqual(len(data["order"]["items"]), 1)
        self.assertEqual(len(data["order"]["tracking"]), 1)
        self.assertEqual(CartItem.objects.filter(user=self.user).count(), 0)

    def test_total_ignores_client_supplied_prices(self):
        self.client.login(username=self.user.email, password=PASSWORD)
        self._fill_cart(quantity=2)
        _, data = self._post(
            self._payload(totalAmount="1.00", items=[{"unitPrice": "0.01", "quantity": 1}])
        )
        self.assertEqual(data["order"]["totalAmount"], "40.00")

    def test_missing_shipping_details_are_rejected(self):
        self.client.login(username=self.user.email, password=PASSWORD)
        self._fill_cart()
        response, _ = self._post(self._payload(shippingCity=""))
        self.assertEqual(response.status_code, 400)
        self.assertFalse(Order.objects.exists())

    def test_invalid_payment_method_is_rejected(self):
        self.client.login(username=self.user.email, password=PASSWORD)
        self._fill_cart()
        self.assertEqual(self._post(self._payload(paymentMethod="BITCOIN"))[0].status_code, 400)

    def test_empty_cart_is_rejected(self):
        self.client.login(username=self.user.email, password=PASSWORD)
        response, data = self._post(self._payload())
        self.assertEqual(response.status_code, 400)
        self.assertEqual(data["error"], "Cart is empty")

    def test_listing_shows_only_your_orders(self):
        other = User.objects.create_user(email="other@b.com", password=PASSWORD, name="Other")
        make_order(other)
        mine = make_order(self.user)

        self.client.login(username=self.user.email, password=PASSWORD)
        data = json.loads(self.client.get(self.url).content)
        self.assertEqual([o["reference"] for o in data["orders"]], [mine.reference])

    def test_tracking_endpoint(self):
        order = make_order(self.user)
        order.add_tracking(Order.Status.PENDING, "Order placed successfully")
        self.client.login(username=self.user.email, password=PASSWORD)

        url = reverse("api:order_tracking", args=[order.reference])
        data = json.loads(self.client.get(url).content)
        self.assertEqual(data["order"]["reference"], order.reference)
        self.assertEqual(len(data["tracking"]), 1)

    def test_tracking_hides_other_peoples_orders(self):
        other = User.objects.create_user(email="other@b.com", password=PASSWORD, name="Other")
        theirs = make_order(other)
        self.client.login(username=self.user.email, password=PASSWORD)
        response = self.client.get(reverse("api:order_tracking", args=[theirs.reference]))
        self.assertEqual(response.status_code, 404)

    def test_tracking_requires_login(self):
        order = make_order(self.user)
        response = self.client.get(reverse("api:order_tracking", args=[order.reference]))
        self.assertEqual(response.status_code, 401)
