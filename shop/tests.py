"""Catalog pricing, cart behaviour and shop views."""

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from . import catalog
from . import cart as cart_service
from .models import CartItem, CustomDesign, Product

User = get_user_model()


class CatalogDataTests(TestCase):
    """The catalog is a straight port of data/catalog.ts; guard the numbers."""

    def test_option_ids_and_factors_match_the_original(self):
        self.assertEqual(
            [m.id for m in catalog.MATERIALS], ["cotton", "organic", "heavy", "sport"]
        )
        self.assertEqual(
            [s.id for s in catalog.STYLES], ["regular", "oversized", "slim", "longsleeve"]
        )
        self.assertEqual(catalog.get_material("organic").cost_factor, Decimal("1.2"))
        self.assertEqual(catalog.get_style("longsleeve").cost_factor, Decimal("1.15"))
        self.assertEqual(catalog.BASE_PRICE, Decimal("18"))

    def test_colors_and_sizes(self):
        self.assertEqual(
            [c.id for c in catalog.COLORS],
            ["black", "white", "cream", "navy", "sage", "rose"],
        )
        self.assertEqual(catalog.get_color("black").hex, "#020617")
        self.assertEqual(catalog.SIZES, ["XS", "S", "M", "L", "XL"])
        self.assertEqual(catalog.DEFAULT_SIZE, "M")

    def test_ready_products(self):
        self.assertEqual(len(catalog.READY_PRODUCTS), 7)
        for entry in catalog.READY_PRODUCTS:
            self.assertGreater(entry.price, Decimal("0"))
            self.assertIn(entry.material_id, catalog.MATERIALS_BY_ID)
            self.assertIn(entry.style_id, catalog.STYLES_BY_ID)
            self.assertIn(entry.base_color_id, catalog.COLORS_BY_ID)

    def test_unknown_ids_fall_back_instead_of_raising(self):
        self.assertEqual(catalog.get_material("nope").id, "cotton")
        self.assertEqual(catalog.get_style("nope").id, "regular")
        self.assertEqual(catalog.get_color("nope").id, "black")
        self.assertEqual(catalog.normalize_size("xl"), "XL")
        self.assertEqual(catalog.normalize_size("nope"), catalog.DEFAULT_SIZE)


class PricingTests(TestCase):
    def test_base_build_costs_base_price(self):
        price = catalog.calculate_custom_price(material_id="cotton", style_id="regular")
        self.assertEqual(price, Decimal("18.00"))

    def test_material_and_style_uplift(self):
        # 18 + 18*0.2 + 18*0.1 = 23.40
        price = catalog.calculate_custom_price(material_id="organic", style_id="oversized")
        self.assertEqual(price, Decimal("23.40"))

    def test_complexity_multiplier(self):
        simple = catalog.calculate_custom_price(material_id="cotton", style_id="regular")
        complex_ = catalog.calculate_custom_price(
            material_id="cotton", style_id="regular", design_complexity="complex"
        )
        self.assertEqual(complex_, (simple * Decimal("1.3")).quantize(Decimal("0.01")))

    def test_quantity_discount_tiers(self):
        kwargs = {"material_id": "cotton", "style_id": "regular"}
        self.assertEqual(catalog.calculate_custom_price(**kwargs, quantity=4), Decimal("18.00"))
        self.assertEqual(catalog.calculate_custom_price(**kwargs, quantity=5), Decimal("17.10"))
        self.assertEqual(catalog.calculate_custom_price(**kwargs, quantity=10), Decimal("16.20"))

    def test_complexity_from_element_count(self):
        self.assertEqual(catalog.design_complexity_for(0), "simple")
        self.assertEqual(catalog.design_complexity_for(1), "medium")
        self.assertEqual(catalog.design_complexity_for(5), "complex")

    def test_price_is_a_quantized_decimal(self):
        price = catalog.calculate_custom_price(material_id="heavy", style_id="longsleeve")
        self.assertIsInstance(price, Decimal)
        self.assertEqual(price.as_tuple().exponent, -2)


class ProductModelTests(TestCase):
    def test_slug_is_generated_and_deduplicated(self):
        first = Product.objects.create(name="Sage Street Tee", price=Decimal("25"))
        second = Product.objects.create(name="Sage Street Tee", price=Decimal("25"))
        self.assertEqual(first.slug, "sage-street-tee")
        self.assertEqual(second.slug, "sage-street-tee-2")

    def test_absolute_url_uses_the_slug(self):
        product = Product.objects.create(name="City Minimal Tee", price=Decimal("24"))
        self.assertEqual(product.get_absolute_url(), f"/shop/{product.slug}/")


class CustomDesignTests(TestCase):
    def test_element_count_reads_the_design_json(self):
        design = CustomDesign(design_data={"elements": [{"type": "text"}, {"type": "image"}]})
        self.assertEqual(design.element_count, 2)

    def test_element_count_tolerates_junk(self):
        self.assertEqual(CustomDesign(design_data={}).element_count, 0)
        self.assertEqual(CustomDesign(design_data={"elements": "nope"}).element_count, 0)

    def test_recalculate_ignores_any_client_supplied_price(self):
        design = CustomDesign(
            material_id="organic",
            style_id="oversized",
            quantity=1,
            unit_price=Decimal("1.00"),
            design_data={},
        )
        design.recalculate_unit_price()
        self.assertEqual(design.unit_price, Decimal("23.40"))


class CartServiceTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="cart@example.com", password="secret123", name="Cart Tester"
        )
        self.product = Product.objects.create(name="Test Tee", price=Decimal("20.00"))

    def _request(self, user=None):
        """A request carrying a real session, as the cart helpers expect."""
        from django.contrib.auth.models import AnonymousUser
        from importlib import import_module

        from django.conf import settings
        from django.test import RequestFactory

        request = RequestFactory().get("/")
        engine = import_module(settings.SESSION_ENGINE)
        request.session = engine.SessionStore()
        request.user = user or AnonymousUser()
        return request

    def test_add_to_cart_creates_a_line(self):
        request = self._request(self.user)
        item = cart_service.add_to_cart(
            request, name="Test Tee", unit_price=Decimal("20.00"), product=self.product, size="M"
        )
        self.assertEqual(item.user, self.user)
        self.assertEqual(item.quantity, 1)
        self.assertEqual(item.line_total, Decimal("20.00"))

    def test_identical_lines_merge_instead_of_duplicating(self):
        request = self._request(self.user)
        for _ in range(3):
            cart_service.add_to_cart(
                request,
                name="Test Tee",
                unit_price=Decimal("20.00"),
                product=self.product,
                size="M",
                color="black",
            )
        self.assertEqual(CartItem.objects.count(), 1)
        self.assertEqual(CartItem.objects.get().quantity, 3)

    def test_different_size_is_a_separate_line(self):
        request = self._request(self.user)
        for size in ("M", "L"):
            cart_service.add_to_cart(
                request,
                name="Test Tee",
                unit_price=Decimal("20.00"),
                product=self.product,
                size=size,
            )
        self.assertEqual(CartItem.objects.count(), 2)

    def test_custom_designs_never_merge(self):
        request = self._request(self.user)
        for _ in range(2):
            design = CustomDesign.objects.create(user=self.user, unit_price=Decimal("18.00"))
            cart_service.add_to_cart(
                request, name="Custom", unit_price=Decimal("18.00"), custom_design=design
            )
        self.assertEqual(CartItem.objects.count(), 2)

    def test_anonymous_cart_is_keyed_by_session(self):
        request = self._request()
        item = cart_service.add_to_cart(
            request, name="Test Tee", unit_price=Decimal("20.00"), product=self.product
        )
        self.assertIsNone(item.user)
        self.assertEqual(item.session_key, request.session.session_key)

    def test_update_quantity_and_delete_at_zero(self):
        request = self._request(self.user)
        item = cart_service.add_to_cart(
            request, name="Test Tee", unit_price=Decimal("20.00"), product=self.product
        )
        cart_service.update_quantity(request, item.pk, 4)
        item.refresh_from_db()
        self.assertEqual(item.quantity, 4)

        self.assertIsNone(cart_service.update_quantity(request, item.pk, 0))
        self.assertFalse(CartItem.objects.filter(pk=item.pk).exists())

    def test_update_quantity_reprices_a_custom_tee(self):
        request = self._request(self.user)
        design = CustomDesign.objects.create(
            user=self.user, material_id="cotton", style_id="regular", unit_price=Decimal("18.00")
        )
        item = cart_service.add_to_cart(
            request, name="Custom", unit_price=design.unit_price, custom_design=design
        )
        cart_service.update_quantity(request, item.pk, 10)
        item.refresh_from_db()
        self.assertEqual(item.unit_price, Decimal("16.20"))

    def test_cannot_touch_another_users_cart(self):
        other = User.objects.create_user(
            email="other@example.com", password="secret123", name="Other"
        )
        theirs = CartItem.objects.create(
            user=other, name="Theirs", quantity=1, unit_price=Decimal("20.00")
        )
        request = self._request(self.user)
        self.assertIsNone(cart_service.update_quantity(request, theirs.pk, 9))
        self.assertFalse(cart_service.remove_item(request, theirs.pk))
        self.assertTrue(CartItem.objects.filter(pk=theirs.pk).exists())

    def test_totals(self):
        request = self._request(self.user)
        cart_service.add_to_cart(
            request,
            name="A",
            unit_price=Decimal("20.00"),
            quantity=2,
            product=self.product,
            size="M",
        )
        cart_service.add_to_cart(
            request, name="B", unit_price=Decimal("15.50"), product=self.product, size="L"
        )
        totals = cart_service.cart_totals(request)
        self.assertEqual(totals["count"], 3)
        self.assertEqual(totals["subtotal"], Decimal("55.50"))

    def test_totals_are_zero_for_an_empty_cart(self):
        totals = cart_service.cart_totals(self._request(self.user))
        self.assertEqual(totals["count"], 0)
        self.assertEqual(totals["subtotal"], Decimal("0.00"))

    def test_clear_cart_only_clears_your_own(self):
        other = User.objects.create_user(
            email="other@example.com", password="secret123", name="Other"
        )
        CartItem.objects.create(user=other, name="Theirs", quantity=1, unit_price=Decimal("5"))
        request = self._request(self.user)
        cart_service.add_to_cart(request, name="Mine", unit_price=Decimal("5"))
        cart_service.clear_cart(request)
        self.assertEqual(CartItem.objects.filter(user=self.user).count(), 0)
        self.assertEqual(CartItem.objects.filter(user=other).count(), 1)


class CartMergeOnLoginTests(TestCase):
    """The anonymous cart must survive the session-key rotation done by login()."""

    def setUp(self):
        self.password = "secret123"
        self.user = User.objects.create_user(
            email="merge@example.com", password=self.password, name="Merger"
        )
        self.product = Product.objects.create(name="Merge Tee", price=Decimal("20.00"))

    def test_anonymous_cart_follows_the_user_through_login(self):
        self.client.post(
            reverse("shop:add_ready_product", args=[self.product.pk]), {"size": "M"}
        )
        self.assertEqual(CartItem.objects.filter(user__isnull=True).count(), 1)

        self.client.post(
            reverse("accounts:login"),
            {"username": self.user.email, "password": self.password},
        )
        self.assertEqual(CartItem.objects.filter(user=self.user).count(), 1)
        self.assertEqual(CartItem.objects.filter(user__isnull=True).count(), 0)

    def test_merge_adds_quantities_onto_an_existing_line(self):
        CartItem.objects.create(
            user=self.user,
            product=self.product,
            name=self.product.name,
            quantity=1,
            unit_price=self.product.price,
            size="M",
            # add_ready_product records the product's colour, so the existing
            # line has to match on it to be considered the same line.
            color="black",
        )
        self.client.post(
            reverse("shop:add_ready_product", args=[self.product.pk]), {"size": "M"}
        )
        self.client.post(
            reverse("accounts:login"),
            {"username": self.user.email, "password": self.password},
        )
        items = CartItem.objects.filter(user=self.user)
        self.assertEqual(items.count(), 1)
        self.assertEqual(items.get().quantity, 2)

    def test_anonymous_design_is_reassigned_on_signup(self):
        design = CustomDesign.objects.create(unit_price=Decimal("18.00"))
        session = self.client.session
        session.save()
        CartItem.objects.create(
            session_key=session.session_key,
            custom_design=design,
            name="Custom",
            quantity=1,
            unit_price=Decimal("18.00"),
        )
        self.client.post(
            reverse("accounts:signup"),
            {
                "name": "New Person",
                "email": "new@example.com",
                "password1": "brandnew123",
                "password2": "brandnew123",
            },
        )
        design.refresh_from_db()
        self.assertIsNotNone(design.user_id)
        self.assertEqual(design.user.email, "new@example.com")


class ShopViewTests(TestCase):
    def setUp(self):
        self.product = Product.objects.create(
            name="Shop Tee", price=Decimal("24.00"), base_color_id="navy"
        )

    def test_index_lists_products(self):
        response = self.client.get(reverse("shop:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Shop Tee")

    def test_index_falls_back_to_the_static_catalog_when_empty(self):
        Product.objects.all().delete()
        response = self.client.get(reverse("shop:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, catalog.READY_PRODUCTS[0].name)

    def test_inactive_products_are_hidden(self):
        self.product.is_active = False
        self.product.save(update_fields=["is_active"])
        response = self.client.get(reverse("shop:index"))
        self.assertNotContains(response, "Shop Tee")

    def test_product_detail(self):
        response = self.client.get(self.product.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Shop Tee")

    def test_unknown_product_is_404(self):
        response = self.client.get("/shop/no-such-tee/")
        self.assertEqual(response.status_code, 404)

    def test_add_then_view_cart(self):
        self.client.post(reverse("shop:add_ready_product", args=[self.product.pk]), {"size": "L"})
        response = self.client.get(reverse("shop:cart"))
        self.assertContains(response, "Shop Tee")
        self.assertEqual(CartItem.objects.get().size, "L")

    def test_add_catalog_product_creates_the_row(self):
        entry = catalog.READY_PRODUCTS[0]
        self.client.post(reverse("shop:add_catalog_product", args=[entry.id]), {"size": "M"})
        self.assertTrue(Product.objects.filter(name=entry.name).exists())
        self.assertEqual(CartItem.objects.count(), 1)

    def test_cart_mutations_reject_get(self):
        item = CartItem.objects.create(
            session_key="x", name="A", quantity=1, unit_price=Decimal("5")
        )
        for name, args in (
            ("shop:update_cart_item", [item.pk]),
            ("shop:remove_cart_item", [item.pk]),
            ("shop:clear_cart", []),
        ):
            with self.subTest(view=name):
                self.assertEqual(self.client.get(reverse(name, args=args)).status_code, 405)

    def test_empty_cart_renders(self):
        response = self.client.get(reverse("shop:cart"))
        self.assertEqual(response.status_code, 200)


class CartBadgeTests(TestCase):
    def test_context_processor_exposes_the_count(self):
        product = Product.objects.create(name="Badge Tee", price=Decimal("20"))
        self.client.post(reverse("shop:add_ready_product", args=[product.pk]), {"quantity": 2})
        response = self.client.get(reverse("shop:index"))
        self.assertEqual(response.context["cart_count"], 2)
        self.assertEqual(response.context["cart_subtotal"], Decimal("40.00"))
