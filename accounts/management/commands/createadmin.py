from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError


UserModel = get_user_model()


class Command(BaseCommand):
    help = "Create or update a store admin account non-interactively."

    def add_arguments(self, parser):
        parser.add_argument("--email", required=True)
        parser.add_argument("--password", required=True)
        parser.add_argument("--name", default="Admin User")

    def handle(self, *args, **options):
        email = UserModel.objects.normalize_email(options["email"])
        password = options["password"]
        if len(password) < 6:
            raise CommandError("Password must be at least 6 characters.")

        user, created = UserModel.objects.get_or_create(
            email=email,
            defaults={"name": options["name"], "role": UserModel.Role.ADMIN},
        )
        user.name = options["name"]
        user.role = UserModel.Role.ADMIN
        user.is_staff = True
        user.is_superuser = True
        user.set_password(password)
        user.save()

        verb = "Created" if created else "Updated"
        self.stdout.write(self.style.SUCCESS(f"{verb} admin account {email}"))
