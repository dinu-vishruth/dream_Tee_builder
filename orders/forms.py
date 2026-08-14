from django import forms

from .models import Order

INPUT_CLASS = "input"


class CheckoutForm(forms.ModelForm):
    """Shipping + payment form, mirroring the old checkout page.

    Required fields match the old API's validation: name, email, address, city,
    ZIP and payment method. Phone, state and country were optional there too.
    """

    class Meta:
        model = Order
        fields = [
            "shipping_name",
            "shipping_email",
            "shipping_phone",
            "shipping_address",
            "shipping_city",
            "shipping_zip",
            "shipping_state",
            "shipping_country",
            "payment_method",
            "notes",
        ]
        labels = {
            "shipping_name": "Full name",
            "shipping_email": "Email",
            "shipping_phone": "Phone",
            "shipping_address": "Address",
            "shipping_city": "City",
            "shipping_zip": "ZIP code",
            "shipping_state": "State",
            "shipping_country": "Country",
            "payment_method": "Payment method",
            "notes": "Order notes",
        }
        widgets = {
            "shipping_address": forms.TextInput(),
            "shipping_phone": forms.TextInput(attrs={"type": "tel"}),
            "notes": forms.Textarea(attrs={"rows": 3, "placeholder": "Anything we should know?"}),
            "payment_method": forms.RadioSelect(),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["payment_method"].choices = Order.PaymentMethod.choices
        self.fields["payment_method"].initial = Order.PaymentMethod.CASH_ON_DELIVERY
        self.fields["shipping_country"].initial = "US"

        for name in ("shipping_phone", "shipping_state", "shipping_country", "notes"):
            self.fields[name].required = False

        for name, field in self.fields.items():
            if name == "payment_method":
                continue
            field.widget.attrs.setdefault("class", INPUT_CLASS)

        # Pre-fill from the account, as the old page did with the auth store.
        if user is not None and user.is_authenticated and not self.is_bound:
            self.fields["shipping_name"].initial = user.name or ""
            self.fields["shipping_email"].initial = user.email or ""
