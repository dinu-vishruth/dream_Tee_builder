from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from shop import cart as cart_service
from shop.models import CartItem, Product

User = get_user_model()


class UserModelTests(TestCase):
    def test_email_is_the_username_field(self):
        user = User.objects.create_user(email="a@b.com", password="secret123", name="Ada")
        self.assertEqual(user.get_username(), "a@b.com")
        self.assertEqual(str(user), "a@b.com")

    def test_email_is_normalised_and_unique(self):
        User.objects.create_user(email="a@b.com", password="secret123", name="Ada")
        self.assertTrue(User.objects.filter(email__iexact="A@B.COM").exists())

    def test_admin_role_implies_staff(self):
        user = User.objects.create_user(
            email="boss@b.com", password="secret123", name="Boss", role=User.Role.ADMIN
        )
        self.assertTrue(user.is_admin)
        self.assertTrue(user.is_staff)

    def test_superuser_counts_as_admin(self):
        user = User.objects.create_superuser(email="su@b.com", password="secret123", name="Su")
        self.assertTrue(user.is_admin)
        self.assertTrue(user.is_superuser)

    def test_plain_user_is_not_admin(self):
        user = User.objects.create_user(email="c@d.com", password="secret123", name="Cy")
        self.assertFalse(user.is_admin)
        self.assertFalse(user.is_staff)

    def test_short_and_display_names(self):
        user = User.objects.create_user(email="c@d.com", password="secret123", name="Cy Customer")
        self.assertEqual(user.get_short_name(), "Cy")
        self.assertEqual(user.display_name, "Cy")
        self.assertEqual(user.get_full_name(), "Cy Customer")

    def test_create_user_requires_an_email(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(email="", password="secret123", name="Nobody")


class EmailBackendTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="a@b.com", password="secret123", name="Ada")

    def test_login_with_email(self):
        self.assertTrue(self.client.login(username="a@b.com", password="secret123"))

    def test_login_is_case_insensitive_on_email(self):
        self.assertTrue(self.client.login(username="A@B.COM", password="secret123"))

    def test_wrong_password_is_rejected(self):
        self.assertFalse(self.client.login(username="a@b.com", password="nope"))

    def test_unknown_email_is_rejected(self):
        self.assertFalse(self.client.login(username="ghost@b.com", password="secret123"))


class SignupViewTests(TestCase):
    url = reverse("accounts:signup")

    def test_signup_creates_an_account_and_logs_in(self):
        response = self.client.post(
            self.url,
            {
                "name": "New Person",
                "email": "new@e.com",
                "password1": "tulip9x42",
                "password2": "tulip9x42",
            },
        )
        self.assertRedirects(response, reverse("core:home"))

        user = User.objects.get(email="new@e.com")
        self.assertEqual(user.name, "New Person")
        self.assertEqual(user.role, User.Role.USER)
        self.assertEqual(self.client.session["_auth_user_id"], str(user.pk))

    def test_duplicate_email_is_rejected(self):
        User.objects.create_user(email="taken@e.com", password="secret123", name="First")
        response = self.client.post(
            self.url,
            {
                "name": "Second",
                "email": "taken@e.com",
                "password1": "tulip9x42",
                "password2": "tulip9x42",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "User with this email already exists.")
        self.assertEqual(User.objects.filter(email__iexact="taken@e.com").count(), 1)

    def test_six_character_password_is_accepted(self):
        # The old app enforced a 6 character minimum, not Django's default 8.
        response = self.client.post(
            self.url,
            # Six characters, and not on Django's common-password list.
            {"name": "Six", "email": "six@e.com", "password1": "tulip9", "password2": "tulip9"},
        )
        self.assertRedirects(response, reverse("core:home"))
        self.assertTrue(User.objects.filter(email="six@e.com").exists())

    def test_short_password_is_rejected(self):
        response = self.client.post(
            self.url,
            {"name": "Five", "email": "five@e.com", "password1": "abc12", "password2": "abc12"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(email="five@e.com").exists())

    def test_mismatched_passwords_are_rejected(self):
        response = self.client.post(
            self.url,
            {"name": "Mm", "email": "mm@e.com", "password1": "tulip9x42", "password2": "tulip9x43"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(email="mm@e.com").exists())

    def test_signed_in_users_are_sent_home(self):
        User.objects.create_user(email="a@b.com", password="secret123", name="Ada")
        self.client.login(username="a@b.com", password="secret123")
        self.assertRedirects(self.client.get(self.url), reverse("core:home"))


class LoginViewTests(TestCase):
    url = reverse("accounts:login")

    def setUp(self):
        self.user = User.objects.create_user(email="a@b.com", password="secret123", name="Ada")

    def test_login_succeeds(self):
        response = self.client.post(self.url, {"username": "a@b.com", "password": "secret123"})
        self.assertRedirects(response, reverse("core:home"))
        self.assertEqual(self.client.session["_auth_user_id"], str(self.user.pk))

    def test_bad_credentials_show_the_old_error_message(self):
        response = self.client.post(self.url, {"username": "a@b.com", "password": "wrong"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Invalid email or password.")

    def test_redirect_parameter_is_honoured(self):
        response = self.client.post(
            f"{self.url}?redirect=/orders/",
            {"username": "a@b.com", "password": "secret123"},
        )
        self.assertRedirects(response, "/orders/")

    def test_offsite_redirect_is_ignored(self):
        response = self.client.post(
            f"{self.url}?redirect=https://evil.example.com/",
            {"username": "a@b.com", "password": "secret123"},
        )
        self.assertRedirects(response, reverse("core:home"))

    def test_logout_requires_post(self):
        self.client.login(username="a@b.com", password="secret123")
        self.assertEqual(self.client.get(reverse("accounts:logout")).status_code, 405)

    def test_logout_clears_the_session(self):
        self.client.login(username="a@b.com", password="secret123")
        response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(response, reverse("core:home"))
        self.assertNotIn("_auth_user_id", self.client.session)


class SessionCartMergeTests(TestCase):
    """Anything added before logging in should follow the visitor into the account."""

    def setUp(self):
        self.user = User.objects.create_user(email="a@b.com", password="secret123", name="Ada")
        self.product = Product.objects.create(name="Tee", price="20.00")

    def test_login_claims_the_anonymous_cart(self):
        self.client.post(
            reverse("shop:add_ready_product", args=[self.product.pk]),
            {"size": "M", "quantity": "2"},
        )
        self.assertEqual(CartItem.objects.filter(user__isnull=True).count(), 1)

        self.client.post(reverse("accounts:login"), {"username": "a@b.com", "password": "secret123"})

        item = CartItem.objects.get()
        self.assertEqual(item.user, self.user)
        self.assertIsNone(item.session_key)
        self.assertEqual(item.quantity, 2)

    def test_signup_claims_the_anonymous_cart(self):
        self.client.post(
            reverse("shop:add_ready_product", args=[self.product.pk]), {"size": "L", "quantity": "1"}
        )
        self.client.post(
            reverse("accounts:signup"),
            {
                "name": "Fresh",
                "email": "fresh@e.com",
                "password1": "tulip9x42",
                "password2": "tulip9x42",
            },
        )
        item = CartItem.objects.get()
        self.assertEqual(item.user, User.objects.get(email="fresh@e.com"))

    def test_merging_folds_duplicate_lines_together(self):
        CartItem.objects.create(
            user=self.user, product=self.product, name="Tee", quantity=1,
            unit_price=self.product.price, size="M", color="black",
        )
        self.client.post(
            reverse("shop:add_ready_product", args=[self.product.pk]),
            {"size": "M", "quantity": "3"},
        )
        self.client.post(reverse("accounts:login"), {"username": "a@b.com", "password": "secret123"})

        item = CartItem.objects.get()
        self.assertEqual(item.quantity, 4)


class ProfileViewTests(TestCase):
    url = reverse("accounts:profile")

    def setUp(self):
        self.user = User.objects.create_user(email="a@b.com", password="secret123", name="Ada")

    def test_profile_requires_login(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response["Location"])

    def test_profile_can_be_updated(self):
        self.client.login(username="a@b.com", password="secret123")
        response = self.client.post(self.url, {"name": "Ada L", "email": "ada@b.com"})
        self.assertRedirects(response, self.url)

        self.user.refresh_from_db()
        self.assertEqual(self.user.name, "Ada L")
        self.assertEqual(self.user.email, "ada@b.com")

    def test_email_taken_by_someone_else_is_rejected(self):
        User.objects.create_user(email="other@b.com", password="secret123", name="Other")
        self.client.login(username="a@b.com", password="secret123")

        response = self.client.post(self.url, {"name": "Ada", "email": "other@b.com"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "That email is already in use.")

        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "a@b.com")


class CreateAdminCommandTests(TestCase):
    def test_command_creates_an_admin(self):
        import io

        from django.core.management import call_command

        out = io.StringIO()
        call_command(
            "createadmin", email="boss@b.com", password="secret123", name="Boss", stdout=out
        )
        self.assertIn("boss@b.com", out.getvalue())
        user = User.objects.get(email="boss@b.com")
        self.assertTrue(user.is_admin)
        self.assertTrue(user.check_password("secret123"))

    def test_command_rejects_a_short_password(self):
        from django.core.management import call_command
        from django.core.management.base import CommandError

        with self.assertRaises(CommandError):
            call_command("createadmin", email="boss@b.com", password="abc", name="Boss")
