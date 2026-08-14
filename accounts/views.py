from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.utils.http import url_has_allowed_host_and_scheme

from shop.cart import merge_session_cart, pre_login_session_key

from .forms import EmailAuthenticationForm, ProfileForm, SignupForm


class DreamTeeLoginView(LoginView):
    """Email/password login.

    Mirrors the old /login page, including the ?redirect= query parameter that
    the Next.js middleware appended when it bounced an anonymous visitor.
    """

    template_name = "accounts/login.html"
    authentication_form = EmailAuthenticationForm
    redirect_authenticated_user = True
    redirect_field_name = "redirect"

    def form_valid(self, response_form):
        # Captured before login(), which rotates the session key.
        session_key = pre_login_session_key(self.request)
        response = super().form_valid(response_form)
        # Carry anything added to the cart before signing in over to the account.
        merge_session_cart(self.request, session_key)
        messages.success(self.request, f"Welcome back, {self.request.user.get_short_name()}.")
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # LoginView keys this by redirect_field_name; expose a stable name for templates.
        context["redirect_to"] = self.get_redirect_url()
        return context


class DreamTeeLogoutView(LogoutView):
    next_page = reverse_lazy("core:home")


def signup(request):
    if request.user.is_authenticated:
        return redirect("core:home")

    redirect_to = _safe_redirect(request, request.POST.get("redirect") or request.GET.get("redirect"))

    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.name = form.cleaned_data["name"]
            user.save()
            session_key = pre_login_session_key(request)
            login(request, user, backend="accounts.backends.EmailBackend")
            merge_session_cart(request, session_key)
            messages.success(request, "Account created. Welcome to Dream Tee.")
            return redirect(redirect_to or "core:home")
    else:
        form = SignupForm()

    return render(request, "accounts/signup.html", {"form": form, "redirect_to": redirect_to})


def _safe_redirect(request, url: str | None) -> str:
    """Only honour same-origin redirect targets, so ?redirect= can't send users off-site."""
    if url and url_has_allowed_host_and_scheme(
        url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return url
    return ""


@login_required
def profile(request):
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated.")
            return redirect("accounts:profile")
    else:
        form = ProfileForm(instance=request.user)

    return render(request, "accounts/profile.html", {"form": form})
