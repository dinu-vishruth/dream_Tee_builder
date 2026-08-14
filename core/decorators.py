from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied

from django.urls import reverse


def admin_required(view_func):
    """Staff/ADMIN-only view guard.

    The old app checked `isAdmin()` client-side and pushed to /login, which meant
    the data was already fetched before the redirect. Here the check runs before
    the view body.
    """

    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        user = request.user
        if not user.is_authenticated:
            return redirect_to_login(request.get_full_path(), reverse("accounts:login"), "redirect")
        if not getattr(user, "is_admin", False):
            raise PermissionDenied("Admin access required.")
        return view_func(request, *args, **kwargs)

    return _wrapped
