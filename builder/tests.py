"""The design studio: config payload, live pricing and save-to-cart."""

import json
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from shop import catalog
from shop.models import CartItem, CustomDesign, Product

from .views import COLOR_THEMES, FONT_FAMILIES, MAX_QUANTITY, TEE_PATHS

User = get_user_model()

DESIGN_DATA = {
    "elements": [
        {"type": "text", "text": "Hello", "x": 10, "y": 20, "fontSize": 32},
        {"type": "image", "src": "data:image/png;base64,AAA", "x": 40, "y": 60},
    ]
}


class StudioPageTests(TestCase):
    url = reverse("builder:index")

    def test_page_renders_for_anonymous_visitors(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Design studio")

    def test_config_is_serialized_for_the_client(self):
        config = self.client.get(self.url).context["config"]
        self.assertEqual(len(config["materials"]), 4)
        self.assertEqual(len(config["styles"]), 4)
        self.assertEqual(len(config["colors"]), 6)
        self.assertEqual(config["sizes"], catalog.SIZES)
        self.assertEqual(config["defaultSize"], catalog.DEFAULT_SIZE)
        self.assertEqual(config["basePrice"], float(catalog.BASE_PRICE))
        self.assertEqual(config["maxQuantity"], MAX_QUANTITY)

    def test_config_carries_the_studio_palettes_and_fonts(self):
        config = self.client.get(self.url).context["config"]
        self.assertEqual(len(config["colorThemes"]), len(COLOR_THEMES))
        self.assertEqual(len(config["fontFamilies"]), len(FONT_FAMILIES))
        self.assertEqual(len(FONT_FAMILIES), 10)
        self.assertIn("regular", config["teePaths"])
        self.assertIn("longsleeve", config["teePaths"])
        self.assertEqual(config["teePaths"], TEE_PATHS)

    def test_config_json_is_embedded_in_the_page(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'id="builder-config"')

    def test_config_urls_resolve(self):
        config = self.client.get(self.url).context["config"]
        self.assertEqual(config["urls"]["price"], reverse("builder:price"))
        self.assertEqual(config["urls"]["save"], reverse("builder:save"))
        self.assertEqual(config["urls"]["cart"], reverse("shop:cart"))

    def test_prefill_from_a_database_product(self):
        product = Product.objects.create(
            name="Sage Street Tee",
            price=Decimal("26.00"),
            material_id="organic",
            style_id="oversized",
            base_color_id="sage",
        )
        prefill = self.client.get(f"{self.url}?product={product.slug}").context["prefill"]
        self.assertEqual(prefill["materialId"], "organic")
        self.assertEqual(prefill["styleId"], "oversized")
        self.assertEqual(prefill["colorId"], "sage")
        self.assertEqual(prefill["name"], "Custom Sage Street Tee")

    def test_prefill_from_a_static_catalog_entry(self):
        entry = catalog.READY_PRODUCTS[0]
        prefill = self.client.get(f"{self.url}?product={entry.id}").context["prefill"]
        self.assertEqual(prefill["materialId"], entry.material_id)
        self.assertEqual(prefill["name"], f"Custom {entry.name}")

    def test_unknown_prefill_is_ignored(self):
        self.assertEqual(self.client.get(f"{self.url}?product=nope").context["prefill"], {})


class PriceEndpointTests(TestCase):
    url = reverse("builder:price")

    def _post(self, payload):
        response = self.client.post(
            self.url, data=json.dumps(payload), content_type="application/json"
        )
        return response, json.loads(response.content)

    def test_base_price(self):
        response, data = self._post({"materialId": "cotton", "styleId": "regular"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["unitPrice"], "18.00")
        self.assertEqual(data["complexity"], "simple")
        self.assertEqual(data["quantity"], 1)

    def test_options_change_the_price(self):
        _, data = self._post({"materialId": "organic", "styleId": "oversized"})
        self.assertEqual(data["unitPrice"], "23.40")

    def test_element_count_drives_complexity(self):
        _, simple = self._post({"elementCount": 0})
        _, medium = self._post({"elementCount": 1})
        _, complex_ = self._post({"elementCount": 4})
        self.assertEqual(simple["complexity"], "simple")
        self.assertEqual(medium["complexity"], "medium")
        self.assertEqual(complex_["complexity"], "complex")

    def test_quantity_discount_and_total(self):
        _, data = self._post({"quantity": 10})
        self.assertEqual(data["unitPrice"], "16.20")
        self.assertEqual(Decimal(data["total"]), Decimal("162.00"))

    def test_quantity_is_clamped(self):
        _, low = self._post({"quantity": 0})
        _, high = self._post({"quantity": 9999})
        self.assertEqual(low["quantity"], 1)
        self.assertEqual(high["quantity"], MAX_QUANTITY)

    def test_junk_input_falls_back_to_defaults(self):
        _, data = self._post({"materialId": "unobtainium", "styleId": "??", "quantity": "abc"})
        self.assertEqual(data["unitPrice"], "18.00")
        self.assertEqual(data["quantity"], 1)

    def test_malformed_json_does_not_500(self):
        response = self.client.post(
            self.url, data="{not json", content_type="application/json"
        )
        self.assertEqual(response.status_code, 200)

    def test_price_rejects_get(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)


class SaveDesignTests(TestCase):
    url = reverse("builder:save")

    def setUp(self):
        self.password = "tulip9x42"
        self.user = User.objects.create_user(
            email="a@b.com", password=self.password, name="Ada"
        )

    def _post_json(self, payload):
        response = self.client.post(
            self.url, data=json.dumps(payload), content_type="application/json"
        )
        return response, json.loads(response.content)

    def test_saving_creates_a_design_and_a_cart_line(self):
        self.client.login(username=self.user.email, password=self.password)
        response, data = self._post_json(
            {
                "name": "My Dream Tee",
                "materialId": "organic",
                "styleId": "oversized",
                "colorId": "sage",
                "size": "L",
                "quantity": 2,
                "designData": DESIGN_DATA,
                "viewSide": "front",
            }
        )
        self.assertEqual(response.status_code, 201)
        self.assertTrue(data["success"])
        self.assertEqual(data["redirect"], reverse("shop:cart"))

        design = CustomDesign.objects.get()
        self.assertEqual(design.user, self.user)
        self.assertEqual(design.name, "My Dream Tee")
        self.assertEqual(design.size, "L")
        self.assertEqual(design.quantity, 2)
        self.assertEqual(design.element_count, 2)

        item = CartItem.objects.get()
        self.assertEqual(item.custom_design, design)
        self.assertEqual(item.quantity, 2)
        self.assertEqual(item.unit_price, design.unit_price)

    def test_price_is_computed_server_side(self):
        """A client-supplied price must be ignored entirely."""
        _, data = self._post_json(
            {
                "materialId": "organic",
                "styleId": "oversized",
                "designData": {},
                "unitPrice": "0.01",
                "price": "0.01",
            }
        )
        self.assertEqual(data["unitPrice"], "23.40")
        self.assertEqual(CustomDesign.objects.get().unit_price, Decimal("23.40"))

    def test_complexity_affects_the_stored_price(self):
        self._post_json({"designData": DESIGN_DATA})
        # Two elements => complex => 18 * 1.3
        self.assertEqual(CustomDesign.objects.get().unit_price, Decimal("23.40"))

    def test_anonymous_designs_are_saved_without_a_user(self):
        response, _ = self._post_json({"designData": {}})
        self.assertEqual(response.status_code, 201)
        design = CustomDesign.objects.get()
        self.assertIsNone(design.user)
        self.assertIsNone(CartItem.objects.get().user)

    def test_invalid_options_fall_back_to_defaults(self):
        self._post_json(
            {"materialId": "nope", "styleId": "nope", "colorId": "nope", "size": "XXXL"}
        )
        design = CustomDesign.objects.get()
        self.assertEqual(design.material_id, "cotton")
        self.assertEqual(design.style_id, "regular")
        self.assertEqual(design.color_id, "black")
        self.assertEqual(design.size, catalog.DEFAULT_SIZE)

    def test_quantity_is_clamped_on_save(self):
        self._post_json({"quantity": 9999})
        self.assertEqual(CustomDesign.objects.get().quantity, MAX_QUANTITY)

    def test_blank_name_gets_the_default(self):
        self._post_json({"name": "   "})
        self.assertEqual(CustomDesign.objects.get().name, "Custom Dream Tee")

    def test_design_data_may_arrive_as_a_json_string(self):
        self._post_json({"designData": json.dumps(DESIGN_DATA)})
        self.assertEqual(CustomDesign.objects.get().element_count, 2)

    def test_view_side_is_restricted_to_front_or_back(self):
        self._post_json({"viewSide": "back"})
        self.assertEqual(CustomDesign.objects.get().view_side, "back")
        CustomDesign.objects.all().delete()
        self._post_json({"viewSide": "sideways"})
        self.assertEqual(CustomDesign.objects.get().view_side, "front")

    def test_preview_image_is_stored(self):
        self._post_json({"previewImage": "data:image/png;base64,AAAA"})
        self.assertEqual(
            CustomDesign.objects.get().preview_image, "data:image/png;base64,AAAA"
        )

    def test_form_post_redirects_to_the_cart(self):
        """The studio still works without JavaScript."""
        response = self.client.post(
            self.url,
            {"name": "Form Tee", "materialId": "cotton", "styleId": "regular", "quantity": "1"},
        )
        self.assertRedirects(response, reverse("shop:cart"))
        self.assertEqual(CustomDesign.objects.get().name, "Form Tee")
        self.assertEqual(CartItem.objects.count(), 1)

    def test_save_rejects_get(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)

    def test_each_save_is_its_own_cart_line(self):
        for _ in range(2):
            self._post_json({"designData": {}})
        self.assertEqual(CustomDesign.objects.count(), 2)
        self.assertEqual(CartItem.objects.count(), 2)
