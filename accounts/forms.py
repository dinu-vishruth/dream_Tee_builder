from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, BaseUserCreationForm


UserModel = get_user_model()

INPUT_CLASS = "input"


class SignupForm(BaseUserCreationForm):
    """Account creation, mirroring the old /signup page.

    Same fields (name, email, password, confirm password) and the same 6
    character minimum, which is enforced by MinimumLengthValidator in settings.
    """

    name = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={"class": INPUT_CLASS, "placeholder": "John Doe"}),
    )
    email = forms.EmailField(
        widget=forms.EmailInput(
            attrs={"class": INPUT_CLASS, "placeholder": "your@email.com", "autocomplete": "email"}
        )
    )

    class Meta:
        model = UserModel
        fields = ("name", "email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].widget.attrs.update(
            {"class": INPUT_CLASS, "placeholder": "••••••••", "autocomplete": "new-password"}
        )
        self.fields["password2"].widget.attrs.update(
            {"class": INPUT_CLASS, "placeholder": "••••••••", "autocomplete": "new-password"}
        )
        self.fields["password1"].label = "Password"
        self.fields["password2"].label = "Confirm password"
        self.fields["password1"].help_text = "Must be at least 6 characters."

    def clean_email(self):
        email = UserModel.objects.normalize_email(self.cleaned_data["email"])
        if UserModel.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("User with this email already exists.")
        return email


class EmailAuthenticationForm(AuthenticationForm):
    """Login form that asks for an email instead of a username."""

    username = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(
            attrs={
                "class": INPUT_CLASS,
                "placeholder": "your@email.com",
                "autocomplete": "email",
                "autofocus": True,
            }
        ),
    )

    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": "Invalid email or password.",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password"].widget.attrs.update(
            {"class": INPUT_CLASS, "placeholder": "••••••••", "autocomplete": "current-password"}
        )


class ProfileForm(forms.ModelForm):
    """Lets a signed-in user edit the details used to pre-fill checkout."""

    class Meta:
        model = UserModel
        fields = ("name", "email")
        widgets = {
            "name": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "email": forms.EmailInput(attrs={"class": INPUT_CLASS}),
        }

    def clean_email(self):
        email = UserModel.objects.normalize_email(self.cleaned_data["email"])
        taken = UserModel.objects.filter(email__iexact=email).exclude(pk=self.instance.pk)
        if taken.exists():
            raise forms.ValidationError("That email is already in use.")
        return email
