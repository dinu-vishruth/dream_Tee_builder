from django import forms

from shop import catalog
from shop.models import Product

INPUT_CLASS = "input"


class ProductForm(forms.ModelForm):
    """Store-admin product form, replacing the /admin/products React form."""

    class Meta:
        model = Product
        fields = [
            "name",
            "description",
            "price",
            "image_url",
            "material_id",
            "style_id",
            "base_color_id",
            "is_active",
        ]
        labels = {
            "name": "Product name",
            "price": "Price ($)",
            "image_url": "Image URL",
            "material_id": "Material",
            "style_id": "Fit",
            "base_color_id": "Base colour",
            "is_active": "Visible in shop",
        }
        widgets = {
            "description": forms.Textarea(
                attrs={"rows": 3, "placeholder": "Describe your product..."}
            ),
            "name": forms.TextInput(attrs={"placeholder": "e.g. Premium Cotton Tee"}),
            "price": forms.NumberInput(attrs={"step": "0.01", "min": "0", "placeholder": "29.99"}),
            "image_url": forms.URLInput(attrs={"placeholder": "https://example.com/image.jpg"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        blank = [("", "—")]
        self.fields["material_id"] = forms.ChoiceField(
            required=False,
            label="Material",
            choices=blank + [(m.id, m.label) for m in catalog.MATERIALS],
        )
        self.fields["style_id"] = forms.ChoiceField(
            required=False,
            label="Fit",
            choices=blank + [(s.id, s.label) for s in catalog.STYLES],
        )
        self.fields["base_color_id"] = forms.ChoiceField(
            required=False,
            label="Base colour",
            choices=blank + [(c.id, c.label) for c in catalog.COLORS],
        )

        for name, field in self.fields.items():
            if name == "is_active":
                field.widget.attrs.setdefault("class", "checkbox")
            else:
                field.widget.attrs.setdefault("class", INPUT_CLASS)

    def clean_price(self):
        price = self.cleaned_data["price"]
        if price is None or price <= 0:
            raise forms.ValidationError("Price must be greater than zero.")
        return price


class OrderStatusForm(forms.Form):
    """Move an order along and record a tracking note."""

    status = forms.ChoiceField(
        choices=[], widget=forms.Select(attrs={"class": INPUT_CLASS})
    )
    message = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"class": INPUT_CLASS, "placeholder": "Tracking note"}),
    )
    location = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"class": INPUT_CLASS, "placeholder": "Location"}),
    )
    tracking_number = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"class": INPUT_CLASS, "placeholder": "Carrier tracking no."}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from orders.models import Order

        self.fields["status"].choices = Order.Status.choices
